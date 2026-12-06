"""CO-02 | Publicación de departamentos desde Equipo y compatibilidad corporativa."""
from django.apps import apps
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from apps.contacto.models import ContactPage
from apps.core.models import SiteConfiguration
from apps.equipo.models import TeamDepartment, TeamMember
from apps.equipo.public_context import public_team_context


class ContactoSinCanalesTests(TestCase):
    def setUp(self):
        self.config = SiteConfiguration.objects.create(
            company_name='GRAVIOR', logo='site/logo.png', short_description='Genética avícola',
            copyright_text='GRAVIOR', whatsapp_number='+593 99 123 4567',
            whatsapp_sales_number='+593 98 123 4567', whatsapp_sales_message='Hola desde {seccion}',
            phone='+593 7 123 4567', address='Dirección de prueba', business_hours='Lunes a viernes',
            google_maps_embed_url='https://www.google.com/maps/embed?pb=prueba',
        )
        # Configuración de prueba con el modelo vigente, sin ejecutar migraciones históricas
        # contra el registro de modelos actual.
        for order, (slug, name) in enumerate((('informacion', 'Información general'), ('ventas', 'Ventas'), ('administracion', 'Administración'), ('logistica', 'Logística'), ('distribucion', 'Distribución'))):
            TeamDepartment.objects.create(slug=slug, name=name, order=order,
                email='ventas@example.com' if slug == 'ventas' else '',
                whatsapp=self.config.whatsapp_sales_number if slug == 'ventas' else '',
                whatsapp_message=self.config.whatsapp_sales_message if slug == 'ventas' else '')
        self.sales = TeamDepartment.objects.get(slug='ventas')
        self.page = ContactPage.get_current()
        for dep in TeamDepartment.objects.all():
            general = dep.slug == 'informacion'
            TeamMember.objects.create(name=f'Contacto de prueba {dep.name}', position='Atención', short_bio='Perfil de prueba', department=dep, show_in_contact=True, email=dep.email, phone=self.config.phone if general else dep.phone, whatsapp=self.config.whatsapp_number if general else dep.whatsapp)
        self.sales_member = self.sales.members.get()

    def test_sin_modelo_contactchannel(self):
        with self.assertRaises(LookupError):
            apps.get_model('contacto', 'ContactChannel')

    def test_contacto_publica_departamentos_y_mapa(self):
        response = self.client.get(reverse('contacto:index'))
        self.assertEqual(response.status_code, 200)
        for value in ('id="tab_eight1"', 'id="tab_eight5"', 'mailto:ventas@example.com', 'https://wa.me/593981234567', 'Horario de atención:', 'https://www.google.com/maps/embed?pb=prueba'):
            self.assertContains(response, value)

    def test_titulo_descripcion_y_visibilidad_administrables(self):
        self.sales_member.position = 'Asesoría comercial personalizada'
        self.sales_member.short_bio = 'Información desde Equipo.'
        self.sales_member.save()
        TeamDepartment.objects.filter(slug='logistica').update(show_in_contact=False)
        response = self.client.get(reverse('contacto:index'))
        self.assertContains(response, self.sales_member.position)
        self.assertContains(response, self.sales_member.short_bio)
        self.assertNotContains(response, '>Logística<span class="tab-border')

    def test_menu_admin(self):
        user = get_user_model().objects.create_superuser('seo-contact-admin', 'admin@example.com', 'test123')
        self.client.force_login(user)
        response = self.client.get(reverse('admin:app_list', kwargs={'app_label': 'contacto'}))
        self.assertContains(response, 'Contenido de Contacto')
        self.assertNotContains(response, 'Canales de atención')
        change = self.client.get(reverse('admin:contacto_contactpage_change', args=[self.page.pk]))
        self.assertEqual(change.status_code, 200)
        self.assertNotContains(change, 'contact_ventas_heading')
        config_page = self.client.get(reverse('admin:core_siteconfiguration_change', args=[self.config.pk]))
        self.assertNotContains(config_page, 'contact_ventas_heading')
        department_page = self.client.get(reverse('admin:equipo_teamdepartment_change', args=[self.sales.pk]))
        self.assertEqual(department_page.status_code, 200)
        self.assertContains(department_page, 'id="id_responsible"')
        self.assertContains(department_page, 'id="id_email"')
        self.assertNotContains(department_page, 'id="id_corporate_email"')

    def test_ventas_sin_numero_no_redirige_a_general(self):
        self.sales_member.whatsapp = ''
        self.sales_member.save(update_fields=['whatsapp'])
        response = self.client.get(reverse('contacto:index'))
        text = response.content.decode('utf-8')
        sales_section = text.split('id="tab_eight2"', 1)[1].split('id="tab_eight3"', 1)[0]
        self.assertNotIn('https://wa.me/', sales_section)

    def test_titulo_y_miniaturas_sin_duplicacion(self):
        self.sales_member.position = 'Consulta productos y genética'
        self.sales_member.photo = 'team/sales.webp'
        self.sales_member.save(update_fields=['position', 'photo'])
        response = self.client.get(reverse('contacto:index'))
        self.assertContains(response, self.sales_member.position)
        self.assertContains(response, 'team/sales.webp')

    def test_departamento_dinamico_y_responsable_autorizado(self):
        dep = TeamDepartment.objects.create(name='Talento Humano', slug='talento-humano', order=9)
        member = TeamMember.objects.create(name='Persona de prueba', position='Responsable', short_bio='Perfil de prueba', department=dep, show_in_team=False, show_in_contact=True, email='autorizado@example.com', whatsapp='+593 98 777 7777')
        # No se necesita elegir un responsable principal para publicar.
        response = self.client.get(reverse('contacto:index'))
        self.assertContains(response, 'Talento Humano')
        self.assertContains(response, 'mailto:autorizado@example.com')
        self.assertContains(response, 'wa.me/593987777777')
        self.assertNotIn(member, public_team_context()['team_members'])
        member.show_in_contact = False
        member.save(update_fields=['show_in_contact'])
        response = self.client.get(reverse('contacto:index'))
        self.assertNotContains(response, 'mailto:autorizado@example.com')
        self.assertNotContains(response, 'wa.me/593987777777')
        self.assertNotContains(response, 'Talento Humano')

    def test_productos_reutiliza_whatsapp_de_ventas(self):
        self.sales.whatsapp = '+593 98 888 8888'
        self.sales.save(update_fields=['whatsapp'])
        url = self.config.whatsapp_department_url('ventas', seccion='Productos', producto='Pollito bebé', linea='Cobb500')
        self.assertIn('wa.me/593988888888', url)
        self.assertIn('Cobb500', url)

    def test_ocultar_todos_no_reactiva_configuracion_anterior(self):
        TeamDepartment.objects.all().update(show_in_contact=False)
        response = self.client.get(reverse('contacto:index'))
        self.assertNotContains(response, 'id="tab_eight1"')

    def test_datos_antiguos_no_aparecen_sin_integrantes(self):
        self.sales.members.update(show_in_contact=False)
        self.sales.heading = 'Título histórico no publicado'
        self.sales.save(update_fields=['heading'])
        response = self.client.get(reverse('contacto:index'))
        self.assertNotContains(response, 'Título histórico no publicado')
        self.assertNotIn('mailto:ventas@example.com', response.content.decode('utf8').split('id="gravior-contacto-02"', 1)[1].split('<!-- FIN CO-02 -->', 1)[0])
        self.assertNotContains(response, '>Ventas<span class="tab-border')
        self.assertContains(response, '>Información general<span class="tab-border')

    def test_varios_integrantes_y_controles_independientes(self):
        self.sales_member.contact_show_email = False
        self.sales_member.contact_show_phone = False
        self.sales_member.contact_show_whatsapp = False
        self.sales_member.phone = '+593 7 222 1111'
        self.sales_member.save()
        second = TeamMember.objects.create(name='Segundo contacto autorizado', position='Asesor', short_bio='Prueba', department=self.sales, show_in_contact=True, photo='team/perfil.webp', email='segundo@example.com', contact_whatsapp_source='individual')
        self.sales.responsible = second
        self.sales.full_clean()
        self.sales.save()
        response = self.client.get(reverse('contacto:index'))
        html = response.content.decode('utf8')
        self.assertContains(response, 'Segundo contacto autorizado')
        self.assertContains(response, self.sales_member.name)
        self.assertContains(response, 'team/perfil.webp')
        self.assertNotContains(response, 'wa.me/593981234567')
        self.assertNotContains(response, 'tel:+59372221111')
        section = html.split('id="gravior-contacto-02"', 1)[1].split('<!-- FIN CO-02 -->', 1)[0]
        self.assertIn('mailto:ventas@example.com', section)
        self.assertIn('Correo de Ventas:', section)
        self.assertNotIn('mailto:segundo@example.com', section)
        self.assertEqual(html.count('>Ventas<span class="tab-border'), 1)
        self.assertLess(html.index('Segundo contacto autorizado'), html.index(self.sales_member.name))

    def test_integrantes_inactivos_o_sin_departamento_no_se_publican(self):
        self.sales_member.is_active = False
        self.sales_member.save(update_fields=['is_active'])
        TeamMember.objects.create(name='Sin categoría autorizada', position='Prueba', short_bio='Prueba', show_in_contact=True)
        response = self.client.get(reverse('contacto:index'))
        self.assertNotContains(response, self.sales_member.name)
        self.assertNotContains(response, 'Sin categoría autorizada')
        self.assertNotContains(response, '>Ventas<span class="tab-border')
