"""Pruebas del SEO por página; ejecutar: python manage.py test apps.core.tests_seo."""
from io import BytesIO
from tempfile import TemporaryDirectory

from django.core.files.base import ContentFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from apps.inicio.models import HomePageContent
from apps.core.seo import PAGE_DATA


class SEODePaginasTests(TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory(prefix='seo_gravior_test_')
        self.settings_override = override_settings(MEDIA_ROOT=self.temp.name)
        self.settings_override.enable()

    def tearDown(self):
        self.settings_override.disable()
        self.temp.cleanup()

    def test_metadatos_de_diez_paginas(self):
        for key, (view, _, _, _) in PAGE_DATA.items():
            response = self.client.get(reverse(view))
            self.assertEqual(response.status_code, 200, key)
            content = response.content.decode('utf-8')
            self.assertIn('property="og:image"', content, key)
            self.assertIn('name="twitter:card"', content, key)
            self.assertIn('rel="canonical"', content, key)

    def test_imagen_social_1200_630_y_original_conservada(self):
        instance = HomePageContent.objects.first() or HomePageContent.objects.create()
        original = Image.new('RGB', (500, 900), (70, 155, 110))
        buffer = BytesIO()
        original.save(buffer, format='PNG')
        instance.seo_image.save('mi-imagen.png', ContentFile(buffer.getvalue()), save=True)
        response = self.client.get(reverse('seo_image', kwargs={'key':'inicio'}))
        self.assertEqual(response.status_code, 200)
        result = Image.open(BytesIO(b''.join(response.streaming_content)))
        self.assertEqual(result.size, (1200, 630))
        with instance.seo_image.open('rb') as stream:
            self.assertEqual(Image.open(stream).size, (500, 900))

    def test_textos_editables_y_automaticos(self):
        instance = HomePageContent.objects.first() or HomePageContent.objects.create()
        instance.seo_title = 'Inicio personalizado GRAVIOR'
        instance.seo_social_title = 'Enlace personalizado para redes'
        instance.save(update_fields=['seo_title', 'seo_social_title'])
        response = self.client.get('/')
        html = response.content.decode('utf8')
        self.assertIn('<title>Inicio personalizado GRAVIOR</title>', html)
        self.assertIn('property="og:title" content="Enlace personalizado para redes"',html)
        instance.seo_title=''
        instance.seo_social_title=''
        instance.save(update_fields=['seo_title','seo_social_title'])
        response=self.client.get('/')
        self.assertNotIn('<title>Inicio personalizado GRAVIOR</title>',response.content.decode('utf8'))
