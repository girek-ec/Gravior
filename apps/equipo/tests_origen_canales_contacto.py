from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from apps.core.models import SiteConfiguration
from .models import TeamDepartment, TeamMember
from .contact_channels import public_contact_tabs


class ContactChannelSourceTests(TestCase):
    def setUp(self):
        self.config = SiteConfiguration.objects.create(
            company_name='GRAVIOR', logo='site/logo.png',
            short_description='Genética avícola', copyright_text='GRAVIOR',
            whatsapp_number='+593 99 000 0000', whatsapp_enabled=True,
        )
        self.dep = TeamDepartment.objects.create(name='Área prueba', email='area@example.com', phone='+593 7 222 3333', whatsapp='+593 99 222 3333')
        self.primary = TeamMember.objects.create(name='Responsable prueba', position='Jefe', short_bio='Perfil', department=self.dep, email='persona@example.com', phone='+593 7 111 2222', whatsapp='+593 99 111 2222', show_in_contact=True)
        self.other = TeamMember.objects.create(name='Otro prueba', position='Asesor', short_bio='Perfil', department=self.dep, phone='+593 7 444 5555', whatsapp='+593 99 444 5555', show_in_contact=True)
        self.dep.responsible = self.primary
        self.dep.save(update_fields=['responsible'])

    def channels(self):
        return next(t.contacts for t in public_contact_tabs() if t.name == self.dep.name)

    def test_auto_and_independent_sources(self):
        primary, other = self.channels()
        self.assertEqual((primary.phone, primary.whatsapp_number), (self.dep.phone, self.dep.whatsapp))
        self.assertEqual((other.phone, other.whatsapp_number), (self.other.phone, self.other.whatsapp))
        self.primary.contact_phone_source = 'individual'
        self.primary.save(update_fields=['contact_phone_source'])
        self.other.contact_whatsapp_source = 'department'
        self.other.save(update_fields=['contact_whatsapp_source'])
        primary, other = self.channels()
        self.assertEqual(primary.phone, self.primary.phone)
        self.assertEqual(primary.whatsapp_number, self.dep.whatsapp)
        self.assertEqual(other.whatsapp_number, self.dep.whatsapp)

    def test_missing_and_hidden_never_fallback(self):
        self.dep.phone = ''
        self.dep.show_whatsapp = False
        self.dep.save(update_fields=['phone', 'show_whatsapp'])
        primary = self.channels()[0]
        self.assertEqual(primary.phone, '')
        self.assertEqual(primary.phone_link, '')
        self.assertEqual(primary.whatsapp_number, '')
        self.assertFalse(primary.show_whatsapp)
        self.primary.contact_phone_source = 'individual'
        self.primary.contact_show_phone = False
        self.primary.save(update_fields=['contact_phone_source', 'contact_show_phone'])
        self.assertEqual(self.channels()[0].phone, '')

    def test_public_buttons_use_selected_numbers(self):
        response = self.client.get(reverse('contacto:index'))
        self.assertContains(response, 'Teléfono de Área prueba:')
        self.assertContains(response, 'WhatsApp de Área prueba:')
        self.assertContains(response, 'tel:+59372223333', count=2)
        self.assertContains(response, 'wa.me/593992223333')
        self.assertNotContains(response, 'tel:+59371112222')
        self.assertNotContains(response, 'wa.me/593991112222')
        self.config.whatsapp_enabled = False
        self.config.save(update_fields=['whatsapp_enabled'])
        self.assertNotContains(self.client.get(reverse('contacto:index')), 'wa.me/593992223333')

    def test_admin_sources_and_single_photo(self):
        self.client.force_login(get_user_model().objects.create_superuser('channels-admin', 'admin@example.com', 'test123'))
        response = self.client.get(reverse('admin:equipo_teammember_change', args=[self.primary.pk]))
        self.assertEqual(response.status_code, 200)
        fields = response.context['adminform'].form.fields
        for field in ('contact_email_source', 'contact_phone_source', 'contact_whatsapp_source', 'photo', 'team_focus_x', 'contact_focus_x'):
            self.assertIn(field, fields)
        self.assertNotIn('contact_photo', fields)
        self.assertNotIn('contact_use_separate_photo', fields)
