"""CO-02 | Pruebas de publicación independiente de los botones de cada departamento."""
from django.test import TestCase
from django.urls import reverse
from apps.core.models import SiteConfiguration

class BotonesDepartamentosTests(TestCase):
    def setUp(self):
        self.config = SiteConfiguration.objects.create(
            company_name='GRAVIOR', logo='site/logo.png', short_description='Genética avícola',
            copyright_text='GRAVIOR', whatsapp_number='+593 99 111 1111', phone='+593 7 111 1111',
            whatsapp_sales_number='+593 98 222 2222', contact_ventas_phone='+593 7 222 2222',
            whatsapp_administration_number='+593 98 333 3333', contact_administracion_phone='+593 7 333 3333',
            whatsapp_logistics_number='+593 98 444 4444', contact_logistica_phone='+593 7 444 4444',
            whatsapp_distribution_number='+593 98 555 5555', contact_distribucion_phone='+593 7 555 5555',
        )
    def test_cinco_departamentos_muestran_ambos_si_tienen_numero(self):
        html = self.client.get(reverse('contacto:index')).content.decode('utf8')
        for number in ('+59372222222', '+59373333333', '+59374444444', '+59375555555'):
            self.assertIn(f'tel:{number}', html)
        self.assertIn('wa.me/593982222222', html)
        self.assertNotIn('>Enviar consulta', html)
    def test_whatsapp_y_llamada_son_independientes(self):
        self.config.contact_ventas_show_whatsapp = False
        self.config.save(update_fields=['contact_ventas_show_whatsapp'])
        html = self.client.get(reverse('contacto:index')).content.decode('utf8')
        self.assertNotIn('wa.me/593982222222', html)
        self.assertIn('tel:+59372222222', html)
        self.config.contact_ventas_show_whatsapp = True
        self.config.contact_ventas_show_phone = False
        self.config.save(update_fields=['contact_ventas_show_whatsapp', 'contact_ventas_show_phone'])
        html = self.client.get(reverse('contacto:index')).content.decode('utf8')
        self.assertIn('wa.me/593982222222', html)
        self.assertNotIn('tel:+59372222222', html)
        self.assertNotIn('+593 7 222 2222', html)
    def test_desactivar_ambos_y_otras_pestanas_siguen(self):
        self.config.contact_logistica_show_whatsapp = False
        self.config.contact_logistica_show_phone = False
        self.config.save(update_fields=['contact_logistica_show_whatsapp','contact_logistica_show_phone'])
        html = self.client.get(reverse('contacto:index')).content.decode('utf8')
        self.assertNotIn('wa.me/593984444444', html)
        self.assertNotIn('tel:+59374444444', html)
        self.assertIn('wa.me/593983333333', html)
        self.assertIn('Logística', html)
    def test_no_reutilizar_telefono_de_otro_departamento(self):
        self.config.contact_distribucion_phone = ''
        self.config.whatsapp_distribution_number = ''
        self.config.save(update_fields=['contact_distribucion_phone', 'whatsapp_distribution_number'])
        html = self.client.get(reverse('contacto:index')).content.decode('utf8')
        self.assertNotIn('tel:+59375555555', html)
        self.assertNotIn('wa.me/593985555555', html)
    def test_global_whatsapp_se_conserva_como_interruptor_general(self):
        self.config.whatsapp_enabled = False
        self.config.save(update_fields=['whatsapp_enabled'])
        html = self.client.get(reverse('contacto:index')).content.decode('utf8')
        self.assertNotIn('wa.me/', html)
        self.assertIn('tel:+59372222222', html)
