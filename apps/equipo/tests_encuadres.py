from django.test import TestCase
from .models import TeamMember, TeamDepartment
from .contact_channels import public_contact_tabs


class EncuadresEquipoTests(TestCase):
    def test_foto_unica_y_encuadres_independientes(self):
        dep = TeamDepartment.objects.create(name='Prueba encuadre')
        member = TeamMember.objects.create(name='Persona prueba encuadre', position='Asesor', short_bio='Prueba', department=dep, show_in_contact=True, photo='team/master.webp', team_focus_x=25, contact_focus_y=10, contact_zoom=150)
        member.refresh_from_db()
        self.assertEqual(member.contact_image.name, 'team/master.webp')
        self.assertIn('object-position:25% 50%', member.team_crop_style)
        self.assertIn('object-position:50% 10%', member.contact_crop_style)
        self.assertIn('scale(1.50)', member.contact_crop_style)
        channel = next(c for tab in public_contact_tabs() for c in tab.contacts if c.name == member.name)
        self.assertEqual(channel.tab_image.name, 'team/master.webp')
        self.assertEqual(channel.crop_style, member.contact_crop_style)
        self.assertEqual(member.photo.name, 'team/master.webp')

    def test_sin_fotografia(self):
        member = TeamMember(name='Prueba')
        self.assertFalse(member.contact_image)
        fields = {f.name for f in TeamMember._meta.get_fields()}
        self.assertNotIn('contact_photo', fields)
        self.assertNotIn('contact_use_separate_photo', fields)
