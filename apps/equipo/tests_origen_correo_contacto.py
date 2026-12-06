from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from .models import TeamDepartment, TeamMember
from .contact_channels import public_contact_tabs


class ContactEmailSourceTests(TestCase):
    def setUp(self):
        self.dep = TeamDepartment.objects.create(name='Ventas', email='ventas@example.com')
        self.member = TeamMember.objects.create(name='Responsable', position='Jefe', short_bio='Perfil', department=self.dep, email='persona@example.com', show_in_contact=True)
        self.other = TeamMember.objects.create(name='Asesor', position='Asesor', short_bio='Perfil', department=self.dep, email='asesor@example.com', show_in_contact=True)
        self.dep.responsible = self.member
        self.dep.save(update_fields=['responsible'])

    def channels(self):
        return public_contact_tabs()[0].contacts

    def test_auto_selects_department_only_for_primary(self):
        primary, other = self.channels()
        self.assertEqual((primary.email, primary.email_label), ('ventas@example.com', 'Correo de Ventas'))
        self.assertEqual(other.email, 'asesor@example.com')
        self.dep.email = 'nuevo@example.com'
        self.dep.save(update_fields=['email'])
        self.assertEqual(self.channels()[0].email, 'nuevo@example.com')

    def test_explicit_sources(self):
        self.member.contact_email_source = 'individual'
        self.member.save(update_fields=['contact_email_source'])
        self.other.contact_email_source = 'department'
        self.other.save(update_fields=['contact_email_source'])
        self.assertEqual([c.email for c in self.channels()], ['persona@example.com', 'ventas@example.com'])

    def test_no_private_fallback_and_visibility(self):
        for field, value in [('email', ''), ('show_institutional_email', False), ('show_email', False)]:
            with self.subTest(field=field):
                original = getattr(self.dep, field)
                setattr(self.dep, field, value)
                self.dep.save(update_fields=[field])
                self.assertEqual(self.channels()[0].email, '')
                setattr(self.dep, field, original)
                self.dep.save(update_fields=[field])
        self.member.contact_show_email = False
        self.member.save(update_fields=['contact_show_email'])
        self.assertEqual(self.channels()[0].email, '')

    def test_admin_option(self):
        self.client.force_login(get_user_model().objects.create_superuser('source-admin', 'admin@example.com', 'test123'))
        response = self.client.get(reverse('admin:equipo_teammember_change', args=[self.member.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertIn('contact_email_source', response.context['adminform'].form.fields)
