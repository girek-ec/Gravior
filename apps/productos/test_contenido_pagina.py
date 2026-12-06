from django.core.exceptions import ValidationError
from django.test import TestCase, SimpleTestCase
from .models import ProductCatalogSEO, ProductCategory, Product, ProductFeature
from .views import resolve_proposal, DEFAULT_PROPOSAL
from apps.core.seo import image_sources


class ProductPageContentTests(TestCase):
    def test_default_and_custom_content(self):
        response = self.client.get('/productos/')
        self.assertContains(response, 'Nuestra propuesta de productos')
        self.assertEqual(ProductCatalogSEO.objects.count(), 0)
        page = ProductCatalogSEO.objects.create(page_title='Catálogo especial', hero_heading='Portada personalizada',
            proposal_heading='Nuestra propuesta personalizada', proposal_points='Punto uno\nPunto dos',
            hero_image='products/page/prueba.webp', seo_title='SEO conservado')
        response = self.client.get('/productos/')
        self.assertContains(response, 'Catálogo especial')
        self.assertContains(response, 'Portada personalizada')
        self.assertContains(response, 'Nuestra propuesta personalizada')
        self.assertContains(response, 'Punto uno')
        self.assertContains(response, 'products/page/prueba.webp')
        self.assertEqual(response.context['proposal_left'], ['Punto uno', 'Punto dos'])
        self.assertEqual(image_sources('productos', page)[0][1].name, 'products/page/prueba.webp')
        self.assertEqual(ProductCatalogSEO.objects.get().seo_title, 'SEO conservado')

    def test_featured_fallback(self):
        category = ProductCategory.objects.create(name='Categoría')
        product = Product.objects.create(category=category, name='Producto', summary='Resumen', description='Descripción',
                                         is_featured=True, banner_image='products/banners/prueba.webp')
        ProductFeature.objects.create(product=product, title='Característica propia', description='Detalle')
        response = self.client.get('/productos/')
        self.assertEqual(response.context['hero_image'].name, 'products/banners/prueba.webp')
        self.assertEqual(response.context['proposal_left'][0], 'Característica propia')

    def test_validation(self):
        with self.assertRaises(ValidationError):
            ProductCatalogSEO(proposal_points='\n'.join(str(i) for i in range(7))).full_clean()
        ProductCatalogSEO.objects.create()
        with self.assertRaises(ValidationError):
            ProductCatalogSEO().full_clean()
