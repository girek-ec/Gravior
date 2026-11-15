"""CO-02 | Verifica que las pestañas dependan de CG-WA y no de ContactChannel."""
from django.apps import apps
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from apps.contacto.models import ContactPage
from apps.core.models import SiteConfiguration, CorporateEmail


class ContactoSinCanalesTests(TestCase):
    def setUp(self):
        self.config = SiteConfiguration.objects.create(
            company_name='GRAVIOR', logo='site/logo.png', short_description='Genética avícola',
            copyright_text='GRAVIOR', whatsapp_number='+593 99 123 4567',
            whatsapp_sales_number='+593 98 123 4567',
            whatsapp_sales_message='Hola desde {seccion}',
            phone='+593 7 123 4567', address='Dirección de prueba',
            business_hours='Lunes a viernes',
            google_maps_embed_url='https://www.google.com/maps/embed?pb=prueba',
        )
        self.page = ContactPage.get_current()

    def test_sin_modelo_contactchannel(self):
        with self.assertRaises(LookupError):
            apps.get_model('contacto', 'ContactChannel')
        self.assertFalse(any(m.__name__ == 'ContactChannel' for m in apps.get_app_config('contacto').get_models()))

    def test_contacto_publica_cgwa_y_mapa(self):
        CorporateEmail.objects.create(label='Ventas', email='ventas@example.com', email_type='ventas')
        response = self.client.get(reverse('contacto:index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="tab_eight1"')
        self.assertContains(response, 'id="tab_eight5"')
        self.assertContains(response, 'mailto:ventas@example.com')
        self.assertContains(response, 'https://wa.me/593981234567')
        self.assertContains(response, 'Horario de atención:')
        self.assertContains(response, 'https://www.google.com/maps/embed?pb=prueba')

    def test_titulo_descripcion_y_visibilidad_administrables(self):
        self.config.contact_ventas_heading = 'Asesoría comercial personalizada'
        self.config.contact_ventas_description = 'Información desde Configuración general.'
        self.config.contact_logistica_enabled = False
        self.config.save()
        response = self.client.get(reverse('contacto:index'))
        self.assertContains(response, 'Asesoría comercial personalizada')
        self.assertContains(response, 'Información desde Configuración general.')
        self.assertNotContains(response, '>Logística<span class="tab-border')

    def test_menu_admin_solo_tres_modelos(self):
        admin = get_user_model().objects.create_superuser('seo-contact-admin', 'admin@example.com', 'test123')
        self.client.force_login(admin)
        response = self.client.get(reverse('admin:app_list', kwargs={'app_label': 'contacto'}))
        self.assertEqual(response.status_code, 200)
        html = response.content.decode('utf-8')
        self.assertIn('Contenido de Contacto', html)
        self.assertNotIn('Canales de atención', html)
        change = self.client.get(reverse('admin:contacto_contactpage_change', args=[self.page.pk]))
        self.assertEqual(change.status_code, 200)
        self.assertContains(change, 'CO-02 · Departamentos')
        self.assertNotContains(change, 'contact_ventas_heading')
        config_page = self.client.get(reverse('admin:core_siteconfiguration_change', args=[self.config.pk]))
        self.assertEqual(config_page.status_code, 200)
        self.assertContains(config_page, 'contact_ventas_heading')

    def test_ventas_sin_numero_no_redirige_a_general(self):
        # Un departamento sin número no debe enviar consultas al chat general.
        self.config.whatsapp_sales_number = ''
        self.config.save(update_fields=['whatsapp_sales_number'])
        response = self.client.get(reverse('contacto:index'))
        text = response.content.decode('utf-8')
        sales_section = text.split('id="tab_eight2"', 1)[1].split('id="tab_eight3"', 1)[0]
        self.assertNotIn('https://wa.me/', sales_section)

    def test_cg_titulo_y_miniaturas_sin_duplicacion(self):
        self.config.contact_ventas_heading = 'Consulta productos y genética'
        self.config.whatsapp_sales_image = 'site/whatsapp/sales.webp'
        self.config.save(update_fields=['contact_ventas_heading', 'whatsapp_sales_image'])
        response = self.client.get(reverse('contacto:index'))
        self.assertContains(response, 'Consulta productos y genética')
        self.assertContains(response, 'site/whatsapp/sales.webp')
