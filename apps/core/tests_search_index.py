"""Pruebas de indexación pública; no modifican datos reales."""
from datetime import timedelta
from xml.etree import ElementTree as ET

from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from apps.actualidad.models import Post, PostCategory
from apps.contacto.models import ContactPage

NS = {'s': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
BASE = 'https://gravior.ec'


@override_settings(SEO_SITE_URL=BASE)
class SearchIndexTests(TestCase):
    def locations(self):
        response = self.client.get(reverse('sitemap_xml'))
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response['Content-Type'].startswith('application/xml'))
        root = ET.fromstring(response.content)
        return [node.text for node in root.findall('s:url/s:loc', NS)]

    def test_public_pages_without_products(self):
        expected = {BASE + path for path in (
            '/', '/nosotros/', '/genetica/', '/calidad-bioseguridad/',
            '/instalaciones/', '/equipo/', '/aliados/', '/actualidad/', '/contacto/',
        )}
        actual = self.locations()
        self.assertEqual(set(actual), expected)
        self.assertEqual(len(actual), len(set(actual)))

    def test_robots_points_to_canonical_sitemap(self):
        response = self.client.get(reverse('robots_txt'))
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response['Content-Type'].startswith('text/plain'))
        self.assertContains(response, 'User-agent: *')
        self.assertContains(response, 'Disallow: /admin/')
        self.assertContains(response, 'Sitemap: ' + BASE + '/sitemap.xml')
        self.assertNotContains(response, 'Disallow: /productos/')

    def test_only_public_indexable_posts(self):
        category = PostCategory.objects.create(name='Noticias', slug='noticias')
        inactive = PostCategory.objects.create(name='Oculta', slug='oculta', is_active=False)
        now = timezone.now()
        def create(slug, **kwargs):
            values = dict(category=category, title=slug, slug=slug, excerpt='Resumen',
                          content='Contenido', published_at=now - timedelta(days=1))
            values.update(kwargs)
            return Post.objects.create(**values)
        public = create('publicada')
        hidden = [create('borrador', is_published=False),
                  create('futura', published_at=now + timedelta(days=1)),
                  create('categoria-oculta', category=inactive),
                  create('no-indexar', seo_noindex=True)]
        locations = self.locations()
        self.assertIn(BASE + public.get_absolute_url(), locations)
        for post in hidden:
            self.assertNotIn(BASE + post.get_absolute_url(), locations)

    def test_page_noindex_is_respected(self):
        ContactPage.objects.create(seo_noindex=True)
        self.assertNotIn(BASE + '/contacto/', self.locations())
        self.assertIn(BASE + '/genetica/', self.locations())
