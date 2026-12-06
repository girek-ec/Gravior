from django.test import TestCase
from .models import TeamMember, TeamDepartment
from .contact_channels import public_contact_tabs


class EncuadresEquipoTests(TestCase):
    def test_foto_unica_y_encuadres_independientes(self):
        dep = TeamDepartment.objects.create(name='Prueba encuadre')
        member = TeamMember.objects.create(name='Persona prueba encuadre', position='Asesor', short_bio='Prueba', department=dep, show_in_contact=True, photo='team/master.webp', contact_photo='team/contact/alternate.webp', team_focus_x=25, contact_focus_y=10, contact_zoom=150)
        member.refresh_from_db()
        self.assertEqual(member.contact_image.name, 'team/master.webp')
        self.assertIn('object-position:25% 50%', member.team_crop_style)
        self.assertIn('object-position:50% 10%', member.contact_crop_style)
        self.assertIn('scale(1.50)', member.contact_crop_style)
        channel = next(c for tab in public_contact_tabs() for c in tab.contacts if c.name == member.name)
        self.assertEqual(channel.tab_image.name, 'team/master.webp')
        self.assertEqual(channel.crop_style, member.contact_crop_style)
        member.contact_use_separate_photo = True
        member.save(update_fields=['contact_use_separate_photo'])
        self.assertEqual(member.contact_image.name, 'team/contact/alternate.webp')
        member.contact_use_separate_photo = False
        member.save(update_fields=['contact_use_separate_photo'])
        self.assertEqual(member.contact_photo.name, 'team/contact/alternate.webp')
        self.assertEqual(member.contact_image.name, 'team/master.webp')

    def test_foto_alternativa_sin_maestra(self):
        member = TeamMember(name='Prueba', contact_photo='team/contact/old.webp')
        self.assertEqual(member.contact_image.name, 'team/contact/old.webp')
