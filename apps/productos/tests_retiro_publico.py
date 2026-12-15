from django.contrib.auth import get_user_model
from django.test import TestCase, SimpleTestCase
from django.urls import reverse
from apps.core.seo import PAGE_DATA
from apps.inicio.views import public_solution_url
from .models import Product, ProductCategory, ProductCatalogSEO


class RetiroProductosTests(TestCase):
    def test_redireccion_permanente_y_sin_catalogo(self):
        target = reverse('genetica:index')
        for url in ('/productos/', '/productos', '/productos/?categoria=genetica',
                    '/productos/cobb500/', '/productos/antiguo/extra/'):
            with self.subTest(url=url):
                self.assertRedirects(self.client.get(url), target, status_code=301,
                                     fetch_redirect_response=False)
        response = self.client.get(target)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'gravior/genetica.html')
        self.assertNotIn('productos', PAGE_DATA)
        self.assertIn('genetica', PAGE_DATA)

    def test_navegacion_publica_sin_productos(self):
        for url in ('/', '/genetica/', '/contacto/'):
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200)
            self.assertNotContains(response, 'href="/productos/"')
            self.assertContains(response, 'href="/genetica/"')

    def test_archivo_conservado_y_fuera_del_menu(self):
        category = ProductCategory.objects.create(name='Archivo')
        product = Product.objects.create(name='Producto histórico', category=category,
                                         summary='Resumen', description='Detalle')
        ProductCatalogSEO.objects.create(page_title='Histórico')
        self.client.get('/productos/')
        self.assertTrue(Product.objects.filter(pk=product.pk).exists())
        self.assertEqual(ProductCatalogSEO.objects.get().page_title, 'Histórico')
        user = get_user_model().objects.create_superuser('archivo-pr', 'archivo@example.com', 'test')
        self.client.force_login(user)
        response = self.client.get(reverse('admin:index'))
        labels = [app['app_label'] for app in response.context['app_list']]
        self.assertNotIn('productos', labels)
        self.assertIn('genetica', labels)
        self.assertEqual(self.client.get(reverse('admin:productos_product_change', args=[product.pk])).status_code, 200)


class RetiroEnlacesInicioTests(SimpleTestCase):
    def test_urls_antiguas_y_enlaces_externos(self):
        for url in ('/productos/', '/productos/?categoria=cobb',
                    'https://gravior.ec/productos/#gravior-productos-03',
                    'https://www.gravior.ec/productos/antiguo/'):
            self.assertEqual(public_solution_url(url), reverse('genetica:index'))
        for url in ('/genetica/#gravior-genetica-03', '/contacto/', 'https://example.org/productos/'):
            self.assertEqual(public_solution_url(url), url)
