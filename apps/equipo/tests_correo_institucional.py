from django.apps import apps
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from apps.core.context_processors import institutional_emails
from .models import TeamDepartment, TeamMember
from .contact_channels import public_contact_tabs, resolve_department


class InstitutionalEmailTests(TestCase):
    def test_direct_email_and_visibility(self):
        department = TeamDepartment.objects.create(name='Ventas', email='ventas@example.com')
        self.assertEqual(resolve_department(department, None).email, 'ventas@example.com')
        self.assertEqual(institutional_emails(), [department])
        department.show_institutional_email = False
        department.save(update_fields=['show_institutional_email'])
        self.assertEqual(institutional_emails(), [])
        self.assertEqual(resolve_department(department, None).email, '')

    def test_personal_permissions_remain_independent(self):
        department = TeamDepartment.objects.create(name='Ventas', email='ventas@example.com', show_institutional_email=False)
        member = TeamMember.objects.create(name='Persona', position='Asesor', short_bio='Perfil', department=department, email='persona@example.com', show_in_contact=True)
        self.assertEqual(public_contact_tabs()[0].contacts[0].email, member.email)
        member.contact_show_email = False
        member.save(update_fields=['contact_show_email'])
        self.assertEqual(public_contact_tabs()[0].contacts[0].email, '')

    def test_admin_and_model_removal(self):
        self.client.force_login(get_user_model().objects.create_superuser('email-admin', 'admin@example.com', 'test123'))
        with self.assertRaises(LookupError):
            apps.get_model('core', 'CorporateEmail')
        response = self.client.get(reverse('admin:equipo_teamdepartment_add'))
        self.assertEqual(response.status_code, 200)
        self.assertIn('email', response.context['adminform'].form.fields)
        self.assertNotIn('corporate_email', response.context['adminform'].form.fields)
        self.assertNotContains(self.client.get(reverse('admin:app_list', kwargs={'app_label': 'core'})), 'CG-06 · Correos corporativos')
