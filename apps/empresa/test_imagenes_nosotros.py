from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from .models import AboutPage

class ImagenesNosotrosTests(TestCase):
    def setUp(self):
        self.about = AboutPage.get_current() or AboutPage.objects.create(intro='Presentación', company_description='Descripción', value_proposition='Propuesta')
        self.about.purpose = 'Propósito de prueba'
        self.about.save(update_fields=['purpose'])

    def test_respaldo_static_y_decoracion_opcional(self):
        response = self.client.get(reverse('empresa:index'))
        self.assertContains(response, 'crafto/gravior/about/about-purpose-graphic.webp')
        self.assertContains(response, 'crafto/gravior/about/about-secondary.webp')
        self.assertContains(response, 'gravior/graviorfavicon.png')

    def test_imagenes_media_en_html(self):
        self.about.secondary_image = 'about/vision/test-principal.webp'
        self.about.vision_decoration_image = 'about/vision/test-decoracion.webp'
        self.about.purpose_graphic_image = 'about/purpose/test-grafico.webp'
        self.about.purpose_decoration_image = 'about/purpose/test-lateral.webp'
        self.about.save(update_fields=['secondary_image', 'vision_decoration_image', 'purpose_graphic_image', 'purpose_decoration_image'])
        response = self.client.get(reverse('empresa:index'))
        for name in ('secondary_image', 'vision_decoration_image', 'purpose_graphic_image', 'purpose_decoration_image'):
            self.assertContains(response, getattr(self.about, name).url)
        self.assertNotContains(response, 'crafto/gravior/about/about-purpose-graphic.webp')

    def test_admin_alineado(self):
        user = get_user_model().objects.create_superuser(username='nosotros_test_admin', email='test@example.com', password='test-password')
        self.client.force_login(user)
        response = self.client.get(reverse('admin:empresa_aboutpage_change', args=[self.about.pk]))
        for name in ('secondary_image', 'vision_decoration_image', 'purpose_graphic_image', 'purpose_decoration_image', 'company_description', 'corporate_video_url'):
            self.assertContains(response, f'name="{name}"')
        for name in ('vision_image_contact', 'vision_decoration_contact', 'team_title', 'team_button_text', 'team_banner_image', 'video_button_text'):
            self.assertNotContains(response, f'name="{name}"')
