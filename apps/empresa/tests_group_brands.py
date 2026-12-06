"""NO-06 · Publicación, orden, imágenes y administración de marcas."""
from io import BytesIO
from tempfile import TemporaryDirectory
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image
from .models import AboutPage, GroupBrand

class GroupBrandTests(TestCase):
    def setUp(self):
        self.about = AboutPage.get_current() or AboutPage.objects.create(intro='Presentación', company_description='Descripción', value_proposition='Propuesta')
        self.about.show_group_brands = False
        self.about.save(update_fields=['show_group_brands'])
        self.url = reverse('empresa:index')
    def brand(self, name='Marca de prueba', order=1, **kwargs):
        defaults = dict(name=name, order=order, image='about/brands/test.webp', description='Descripción de prueba', is_active=True)
        defaults.update(kwargs)
        return GroupBrand.objects.create(**defaults)
    def publish(self):
        self.about.show_group_brands = True
        self.about.save(update_fields=['show_group_brands'])
    def test_disabled_section_hides_active_brand(self):
        self.brand()
        self.assertNotContains(self.client.get(self.url), 'id="gravior-nosotros-06"')
    def test_no_publishable_brands_hides_section(self):
        self.publish()
        self.assertNotContains(self.client.get(self.url), 'id="gravior-nosotros-06"')
        self.brand(is_active=False)
        self.brand(name='Sin imagen', image='')
        self.assertNotContains(self.client.get(self.url), 'id="gravior-nosotros-06"')
    def test_active_brands_order_and_no_limit(self):
        self.publish()
        brands = [self.brand(name=f'Marca de prueba {i}', order=i) for i in range(7, 0, -1)]
        self.brand(name='Marca oculta', is_active=False)
        response = self.client.get(self.url)
        self.assertContains(response, 'id="gravior-nosotros-06"', count=1)
        self.assertContains(response, 'group-brand-card"', count=7)
        self.assertNotContains(response, 'Marca oculta')
        self.assertEqual(list(response.context['group_brands']), list(reversed(brands)))
        self.assertContains(response, 'justify-content-center g-4')
    def test_website_link_optional(self):
        self.publish()
        self.brand(website_url='https://example.com/')
        self.brand(name='Sin sitio', order=2)
        response = self.client.get(self.url)
        self.assertContains(response, 'href="https://example.com/"', count=1)
        self.assertContains(response, 'Visitar sitio web', count=1)
    def test_webp_preserves_transparency_and_aspect(self):
        with TemporaryDirectory() as media, override_settings(MEDIA_ROOT=media):
            buffer = BytesIO()
            Image.new('RGBA', (320, 160), (30, 100, 90, 120)).save(buffer, format='PNG')
            brand = self.brand(image=SimpleUploadedFile('logo.png', buffer.getvalue(), content_type='image/png'))
            self.assertTrue(brand.image.name.endswith('.webp'))
            with brand.image.open('rb') as fh, Image.open(fh) as image:
                self.assertEqual(image.format, 'WEBP')
                self.assertEqual(image.size, (320, 160))
                self.assertEqual(image.convert('RGBA').getpixel((0, 0)), (30, 100, 90, 120))
    def test_admin_section_and_brand_form(self):
        User = get_user_model()
        user = User.objects.create_superuser(username='groupbrand_admin', email='admin@example.com', password='test-password')
        self.client.force_login(user)
        response = self.client.get(reverse('admin:empresa_aboutpage_change', args=[self.about.pk]))
        self.assertContains(response, 'NO-06 · Marcas del Grupo GRAVIOR')
        self.assertContains(response, 'name="show_group_brands"')
        self.assertContains(response, reverse('admin:empresa_groupbrand_changelist'))
        response = self.client.get(reverse('admin:empresa_groupbrand_add'))
        self.assertContains(response, 'name="image"')
        self.assertContains(response, 'name="description"')
        self.assertContains(response, 'name="is_active"')
