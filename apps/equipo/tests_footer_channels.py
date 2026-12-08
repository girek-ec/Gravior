from types import SimpleNamespace
from django.template.loader import render_to_string
from django.test import RequestFactory, TestCase
from apps.core.context_processors import site
from apps.core.models import SocialNetwork
from .models import TeamDepartment, TeamMember
from .contact_channels import public_contact_tabs
from .templatetags.footer_channels import footer_department_channels


class FooterChannelTests(TestCase):
    def setUp(self):
        self.config = SimpleNamespace(whatsapp_enabled=True, phone='+593999999999', phone_link='+593999999999', main_email='global@example.com')
        self.dep = TeamDepartment.objects.create(name='Información', slug='informacion', email='info@example.com', phone='+593 7 222 3333', whatsapp='+593 99 111 2222')

    def footer(self):
        return render_to_string('includes/footer.html', {'site_config': self.config})

    def test_default_email_and_explicit_phone_whatsapp(self):
        self.assertEqual([c['kind'] for c in footer_department_channels(self.config)], ['email'])
        self.dep.footer_show_phone = self.dep.footer_show_whatsapp = True
        self.dep.save(update_fields=['footer_show_phone', 'footer_show_whatsapp'])
        html = self.footer()
        for link in ('mailto:info@example.com', 'tel:+59372223333', 'https://wa.me/593991112222'):
            self.assertIn(link, html)
        self.assertNotIn('global@example.com', html)
        self.assertNotIn('tel:+593999999999', html)

    def test_all_disabled_no_fallback(self):
        self.dep.footer_show_email = False
        self.dep.save(update_fields=['footer_show_email'])
        self.assertEqual(footer_department_channels(self.config), [])
        html = self.footer()
        self.assertNotIn('mailto:', html)
        self.assertNotIn('tel:', html)
        self.assertNotIn('https://wa.me/', html)

    def test_email_authorization_and_global_whatsapp(self):
        self.dep.show_institutional_email = False
        self.dep.footer_show_whatsapp = True
        self.dep.save(update_fields=['show_institutional_email', 'footer_show_whatsapp'])
        self.config.whatsapp_enabled = False
        self.assertEqual(footer_department_channels(self.config), [])

    def test_inactive_blank_and_shared_channels(self):
        self.dep.footer_show_phone = True
        self.dep.save(update_fields=['footer_show_phone'])
        TeamDepartment.objects.create(name='Duplicado', order=1, email='INFO@example.com', phone='+59372223333', footer_show_phone=True)
        TeamDepartment.objects.create(name='Inactivo', email='oculto@example.com', is_active=False, footer_show_phone=True)
        TeamDepartment.objects.create(name='Vacío', footer_show_phone=True, footer_show_whatsapp=True)
        channels = footer_department_channels(self.config)
        self.assertEqual([c['kind'] for c in channels], ['phone', 'email', 'phone', 'email'])
        self.assertEqual([c['department_name'] for c in channels], ['Información', 'Información', 'Duplicado', 'Duplicado'])
        html = self.footer()
        self.assertIn('>Información</span>', html)
        self.assertIn('>Duplicado</span>', html)
        self.assertNotIn('>Inactivo</span>', html)
        self.assertNotIn('>Vacío</span>', html)
        self.assertEqual(html.count('class="grv-footer-department"'), 2)

    def test_footer_independent_from_contact(self):
        member = TeamMember.objects.create(name='Responsable', position='Asesor', short_bio='Perfil', department=self.dep, show_in_contact=True)
        self.dep.responsible = member
        self.dep.footer_show_email = False
        self.dep.save(update_fields=['responsible', 'footer_show_email'])
        self.assertEqual(footer_department_channels(self.config), [])
        self.assertEqual(public_contact_tabs()[0].contacts[0].email, self.dep.email)
        self.dep.show_in_contact = False
        self.dep.footer_show_phone = True
        self.dep.save(update_fields=['show_in_contact', 'footer_show_phone'])
        self.assertEqual(public_contact_tabs(), [])
        self.assertEqual([c['kind'] for c in footer_department_channels(self.config)], ['phone'])

    def test_group_order_and_location_above_hours(self):
        self.dep.order = 2
        self.dep.save(update_fields=['order'])
        TeamDepartment.objects.create(name='Ventas', order=1, email='ventas@example.com')
        TeamDepartment.objects.create(name='Logística', order=3, phone='+59372224444', footer_show_email=False, footer_show_phone=True)
        self.config.location_text = 'Piñas, Ecuador'
        self.config.business_hours = 'Lunes a viernes'
        html = self.footer()
        self.assertLess(html.index('>Ventas</span>'), html.index('>Información</span>'))
        self.assertLess(html.index('>Información</span>'), html.index('>Logística</span>'))
        self.assertLess(html.index('>Ubicación</span>'), html.index('>Horario de atención</span>'))
        self.assertIn('tel:+59372224444', html)
        self.assertIn('mailto:ventas@example.com', html)

    def test_social_icons_active_order_and_below_hours(self):
        SocialNetwork.objects.create(name='Instagram', icon_class='fa-brands fa-instagram', url='https://example.com/instagram', order=2)
        SocialNetwork.objects.create(name='Facebook', icon_class='fa-brands fa-facebook-f', url='https://example.com/facebook', order=1)
        SocialNetwork.objects.create(name='Oculta', url='https://example.com/oculta', is_active=False)
        SocialNetwork.objects.create(name='Otra red', url='https://example.com/otra', order=3)
        context = site(RequestFactory().get('/'))
        self.config.business_hours = 'Lunes a viernes'
        context['site_config'] = self.config
        html = render_to_string('includes/footer.html', context)
        self.assertLess(html.index('>Horario de atención</span>'), html.index('>Síguenos</span>'))
        self.assertLess(html.index('https://example.com/facebook'), html.index('https://example.com/instagram'))
        self.assertIn('aria-label="Instagram"', html)
        self.assertIn('class="fa-brands fa-instagram"', html)
        self.assertIn('class="fa-solid fa-link"', html)
        self.assertIn('target="_blank" rel="noopener noreferrer" title="Instagram"', html)
        self.assertNotIn('https://example.com/oculta', html)

    def test_no_active_social_networks_hides_section(self):
        SocialNetwork.objects.create(name='Oculta', url='https://example.com/oculta', is_active=False)
        context = site(RequestFactory().get('/'))
        context['site_config'] = self.config
        html = render_to_string('includes/footer.html', context)
        self.assertNotIn('>Síguenos</span>', html)
        self.assertNotIn('https://example.com/oculta', html)
