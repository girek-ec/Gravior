"""CO-02 | Independencia de botones y departamentos dinámicos."""
from django.test import TestCase
from django.urls import reverse
from apps.core.models import SiteConfiguration
from apps.equipo.models import TeamDepartment, TeamMember


class BotonesDepartamentosTests(TestCase):
    def setUp(self):
        self.config = SiteConfiguration.objects.create(
            company_name='GRAVIOR', logo='site/logo.png', short_description='Genética avícola',
            copyright_text='GRAVIOR', whatsapp_number='+593 99 111 1111', phone='+593 7 111 1111',
        )
        general = TeamDepartment.objects.create(name='Información general', slug='informacion', order=0)
        TeamMember.objects.create(name='Atención de prueba', position='Atención', short_bio='Prueba', department=general, show_in_contact=True, phone=self.config.phone, whatsapp=self.config.whatsapp_number)
        for i, (key, label) in enumerate((('ventas', 'Ventas'), ('administracion', 'Administración'), ('logistica', 'Logística'), ('distribucion', 'Distribución')), 2):
            department = TeamDepartment.objects.create(slug=key, name=label, order=i)
            self.__dict__[key] = department
            TeamMember.objects.create(name=f'Contacto de prueba {label}', position='Atención', short_bio='Prueba', department=department, show_in_contact=True, phone=f'+593 7 {str(i)*3} {str(i)*4}', whatsapp=f'+593 98 {str(i)*3} {str(i)*4}')

    def html(self):
        return self.client.get(reverse('contacto:index')).content.decode('utf8')

    def test_cinco_departamentos_muestran_ambos_si_tienen_numero(self):
        html = self.html()
        for number in ('+59372222222', '+59373333333', '+59374444444', '+59375555555'):
            self.assertIn(f'tel:{number}', html)
        self.assertIn('wa.me/593982222222', html)
        self.assertNotIn('>Enviar consulta', html)

    def test_whatsapp_y_llamada_son_independientes(self):
        self.ventas.show_whatsapp = False
        self.ventas.save(update_fields=['show_whatsapp'])
        html = self.html()
        self.assertNotIn('wa.me/593982222222', html)
        self.assertIn('tel:+59372222222', html)
        self.ventas.show_whatsapp = True
        self.ventas.show_phone = False
        self.ventas.save(update_fields=['show_whatsapp', 'show_phone'])
        html = self.html()
        self.assertIn('wa.me/593982222222', html)
        self.assertNotIn('tel:+59372222222', html)
        self.assertNotIn('+593 7 222 2222', html)

    def test_desactivar_ambos_y_otras_pestanas_siguen(self):
        self.logistica.show_whatsapp = False
        self.logistica.show_phone = False
        self.logistica.save(update_fields=['show_whatsapp', 'show_phone'])
        html = self.html()
        self.assertNotIn('wa.me/593984444444', html)
        self.assertNotIn('tel:+59374444444', html)
        self.assertIn('wa.me/593983333333', html)
        self.assertIn('Logística', html)

    def test_no_reutilizar_telefono_de_otro_departamento(self):
        self.distribucion.members.update(phone='', whatsapp='')
        self.distribucion.phone = '+593 7 555 5555'
        self.distribucion.whatsapp = '+593 98 555 5555'
        self.distribucion.save(update_fields=['phone', 'whatsapp'])
        html = self.html()
        self.assertNotIn('tel:+59375555555', html)
        self.assertNotIn('wa.me/593985555555', html)

    def test_global_whatsapp_se_conserva_como_interruptor_general(self):
        self.config.whatsapp_enabled = False
        self.config.save(update_fields=['whatsapp_enabled'])
        html = self.html()
        self.assertNotIn('wa.me/', html)
        self.assertIn('tel:+59372222222', html)
