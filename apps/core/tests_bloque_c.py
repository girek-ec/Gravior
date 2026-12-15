from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.db.models import ProtectedError
from django.test import TestCase, RequestFactory
from django.urls import reverse

from apps.infraestructura.models import FacilityCategory
from apps.productos.models import Product, ProductCategory, ProductDocument, ProductFeature

from .models import SiteConfiguration
from .tests_bloque_b import TempMediaMixin


class SeedCMixin(TempMediaMixin):
    def seed_c(self, *args):
        out = StringIO()
        call_command('seed_bloque_c', *args, stdout=out)
        return out.getvalue()


class SeedBloqueCTests(SeedCMixin, TestCase):
    def test_seed_loads_every_model(self):
        self.seed_c()
        self.assertEqual(ProductCategory.objects.count(), 3)
        self.assertEqual(Product.objects.count(), 3)
        self.assertTrue(all(p.features.count() >= 3 for p in Product.objects.all()))
        self.assertEqual(ProductDocument.objects.count(), 3)
        self.assertEqual(FacilityCategory.objects.filter(is_active=True).count(), 8)

    def test_visible_texts_are_not_blank(self):
        self.seed_c()
        for product in Product.objects.all():
            for field in ('brand', 'reference', 'summary', 'description', 'application', 'benefits',
                          'inquiry_button_text', 'seo_title', 'seo_description'):
                self.assertTrue(getattr(product, field), (product, field))
        for facility in FacilityCategory.objects.filter(is_active=True):
            for field in ('name', 'title', 'summary', 'description'):
                self.assertTrue(getattr(facility, field), (facility, field))

    def test_sample_pdf(self):
        self.seed_c()
        document = ProductDocument.objects.first()
        self.assertEqual(document.title, 'Documento de ejemplo – reemplazar')
        with document.file.open('rb') as fh:
            self.assertEqual(fh.read(5), b'%PDF-')

    def test_idempotent_and_fill_blanks(self):
        self.seed_c()
        product = Product.objects.get(name='Asesoría técnica')
        product.benefits = ''
        product.summary = 'Resumen del cliente'
        product.save()
        FacilityCategory.objects.filter(name='Área de cuarentena').update(summary='')
        FacilityCategory.objects.filter(name='Área de levante').update(description='Texto del cliente')

        self.seed_c()
        self.assertEqual(Product.objects.count(), 3)
        self.assertEqual(FacilityCategory.objects.count(), 8)
        self.assertEqual(FacilityCategory.objects.get(name='Área de cuarentena').summary, '')
        self.assertEqual(Product.objects.get(name='Asesoría técnica').benefits, '')

        output = self.seed_c('--fill-blanks')
        product = Product.objects.get(name='Asesoría técnica')
        self.assertTrue(product.benefits)
        self.assertEqual(product.summary, 'Resumen del cliente')
        self.assertTrue(FacilityCategory.objects.get(name='Área de cuarentena').summary)
        self.assertEqual(FacilityCategory.objects.get(name='Área de levante').description,
                         'Texto del cliente')
        self.assertIn('benefits', output)
        self.assertIn('No había campos vacíos', self.seed_c('--fill-blanks'))


class BlockCModelTests(SeedCMixin, TestCase):
    def test_protect_and_cascade(self):
        self.seed_c()
        category = ProductCategory.objects.get(name='Genética')
        with self.assertRaises(ProtectedError):
            category.delete()
        product = category.products.get()
        with self.assertRaises(ProtectedError):
            product.delete()
        product.documents.all().delete()
        product.delete()
        self.assertFalse(ProductFeature.objects.filter(product_id=product.pk).exists())


    def test_slugs(self):
        category = ProductCategory.objects.create(name='Línea técnica')
        twin = ProductCategory.objects.create(name='Línea técnica')
        self.assertEqual((category.slug, twin.slug), ('linea-tecnica', 'linea-tecnica-2'))
        facility = FacilityCategory.objects.create(name='Área de prueba', title='Prueba', summary='x')
        self.assertEqual(facility.slug, 'area-de-prueba')
        facility.title = 'Otro título'
        facility.save()
        self.assertEqual(facility.slug, 'area-de-prueba')


class BlockCAdminTests(SeedCMixin, TestCase):
    def setUp(self):
        super().setUp()
        self.client.force_login(get_user_model().objects.create_superuser('admin-c', 'c@example.com', 'x'))

    def test_changelists_and_forms_load(self):
        self.seed_c()
        for name in ('productos_productcategory', 'productos_product', 'productos_productfeature',
                     'productos_productdocument', 'infraestructura_facilitycategory'):
            with self.subTest(name=name):
                self.assertEqual(self.client.get(reverse(f'admin:{name}_changelist')).status_code, 200)
                self.assertEqual(self.client.get(reverse(f'admin:{name}_add')).status_code, 200)

    def test_inlines(self):
        self.seed_c()
        product = Product.objects.first()
        response = self.client.get(reverse('admin:productos_product_change', args=[product.pk]))
        self.assertEqual([f.formset.model for f in response.context['inline_admin_formsets']],
                         [ProductFeature, ProductDocument])
        facility = FacilityCategory.objects.first()
        response = self.client.get(reverse('admin:infraestructura_facilitycategory_change', args=[facility.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, facility.name)

    def test_admin_groups_order(self):
        labels = [app['app_label'] for app in self.client.get(reverse('admin:index')).context['app_list']]
        self.assertEqual(labels[:6], ['core', 'inicio', 'empresa', 'genetica', 'calidad', 'infraestructura'])


class BlockCViewsTests(SeedCMixin, TestCase):
    def archived_catalog(self, url='/productos/'):
        # Test directo del catálogo archivado, no una ruta accesible públicamente.
        from apps.productos.views import ProductListView
        response = ProductListView.as_view()(RequestFactory().get(url))
        response.render()
        return response

    def test_pages_with_empty_tables(self):
        for path in ('/instalaciones/', '/'):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 200)
        self.assertNotContains(self.archived_catalog(), 'col pricing-table-style-10')
        self.assertNotContains(self.client.get('/instalaciones/'), 'class="col gravior-facility-card mb-30px"')

    def test_products_page_and_filter(self):
        self.seed_c()
        response = self.archived_catalog()
        self.assertContains(response, 'col pricing-table-style-10', count=3)
        self.assertContains(response, 'Control sanitario')
        self.assertContains(response, 'Destacado', count=2)
        self.assertContains(response, '?categoria=bioseguridad')
        self.assertContains(response, 'Documento de ejemplo – reemplazar', count=3)
        filtered = self.archived_catalog('/productos/?categoria=bioseguridad')
        self.assertContains(filtered, 'col pricing-table-style-10', count=1)
        self.assertNotContains(filtered, '>Asesoría técnica</span>')
        self.assertEqual(len(filtered.context_data['product_cards']), 1)
        self.assertEqual(filtered.context_data['product_cards'][0]['product'].name, 'Control sanitario')

    def test_inactive_items_are_hidden(self):
        self.seed_c()
        ProductFeature.objects.filter(title='Prevención de riesgos').update(is_active=False)
        ProductDocument.objects.update(is_active=False)
        Product.objects.filter(name='Línea genética').update(is_active=False)
        FacilityCategory.objects.filter(name='Área de cuarentena').update(is_active=False)
        response = self.archived_catalog()
        self.assertNotContains(response, 'Prevención de riesgos')
        self.assertNotContains(response, '.pdf')
        self.assertEqual(len(response.context_data['product_cards']), 2)
        self.assertNotContains(response, '>Línea genética</span>')
        facilities = self.client.get('/instalaciones/')
        self.assertNotContains(facilities, 'Cuarentena')
        self.assertContains(facilities, 'class="col gravior-facility-card mb-30px"', count=7)

    def test_inquiry_button_whatsapp_or_contact(self):
        self.seed_c()
        self.assertContains(self.archived_catalog(), reverse('contacto:index'))
        SiteConfiguration.objects.create(company_name='Empresa', logo='site/logo.png', short_description='x',
                                         whatsapp_number='+593 00 000 0000', whatsapp_message='Hola',
                                         copyright_text='Copyright')
        response = self.archived_catalog()
        self.assertContains(response, 'https://wa.me/593000000000?text=Hola')
        SiteConfiguration.objects.update(whatsapp_enabled=False)
        self.assertNotContains(self.archived_catalog(), 'wa.me')

    def test_facility_cards(self):
        self.seed_c()
        response = self.client.get('/instalaciones/')
        cards = response.context['facility_cards']
        self.assertEqual(cards.model, FacilityCategory)
        self.assertEqual(list(cards.values_list('name', flat=True)), [
            'Área de cuarentena', 'Área de levante', 'Área de producción',
            'Transporte climatizado', 'Higiene y desinfección', 'Área de incubación',
            'Área de logística', 'Área de despacho',
        ])
        self.assertContains(response, 'class="col gravior-facility-card mb-30px"', count=8)
        self.assertContains(response, 'Cuarentena')
        self.assertContains(response, 'gravior/facilities/card-default.webp')

    def test_facility_title_fallback(self):
        FacilityCategory.objects.create(name='Área sin título', summary='Resumen de prueba')
        response = self.client.get('/instalaciones/')
        self.assertContains(response, 'alt="Área sin título"')
        self.assertContains(response, 'aria-label="Área sin título. Resumen de prueba"')

    def test_home_tabs_include_featured_products(self):
        from apps.inicio.models import HomePageContent, HomeSolutionTab
        from apps.productos.models import Product
        from django.urls import reverse

        self.seed_c()

        home = HomePageContent.get_current()
        home.use_custom_solution_tabs = True
        home.save()

        product = Product.objects.get(name='Control sanitario')
        tab = HomeSolutionTab.objects.create(
            product=product, order=1, is_active=True
        )

        expected_url = reverse('genetica:index')

        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Control sanitario')
        self.assertContains(response, f'href="{expected_url}"')
        self.assertEqual(len(response.context['solution_tabs']), 1)
        self.assertEqual(response.context['solution_tabs'][0]['label'], product.name)
        self.assertEqual(response.context['solution_tabs'][0]['url'], expected_url)

        # Desactivar la pestaña y verificar que no exista respaldo automático.
        tab.is_active = False
        tab.save()

        response = self.client.get('/')
        self.assertNotContains(response, 'id="gravior-inicio-05"')
        self.assertEqual(response.context['solution_tabs'], [])