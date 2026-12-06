from importlib import import_module
from django.core.exceptions import FieldDoesNotExist
from django.test import SimpleTestCase, TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from .models import GeneticsPage, GeneticLine, GeneticFeature, GeneticTechnicalSection

migration = import_module('apps.genetica.migrations.0014_depurar_campos_obsoletos_genetica')

class DepuracionGeneticaTests(SimpleTestCase):
    def test_campos_retirados(self):
        for model, fields in ((GeneticsPage, migration.PAGE_REMOVED), (GeneticLine, migration.LINE_REMOVED), (GeneticFeature, migration.FEATURE_REMOVED)):
            for field in fields:
                with self.subTest(model=model.__name__, field=field), self.assertRaises(FieldDoesNotExist):
                    model._meta.get_field(field)

    def test_conservacion_de_respaldo(self):
        page = {'intro_text': 'Texto anterior', 'intro_image': 'genetics/page/existente.webp', 'cta_badge': 'Asesoría', 'cta_highlight': 'Cobb500'}
        cobb = migration.line_updates(page, {'name': 'Cobb500', 'brand_name': 'Cobb', 'intro_text': 'Personalizado'})
        ross = migration.line_updates(page, {'name': 'Ross', 'brand_name': 'Ross AP'})
        self.assertNotIn('intro_text', cobb)
        self.assertEqual(cobb['intro_image'], page['intro_image'])
        self.assertNotIn('intro_image', ross)
        self.assertEqual(ross['cta_highlight'], 'Ross')
        self.assertEqual(ross['cta_badge'], 'Asesoría')
        self.assertFalse(migration.line_updates(page, dict({'name': 'Ross'}, **ross)))

class AdminGeneticaVigenteTests(TestCase):
    def test_admin_y_lineas_independientes(self):
        page = GeneticsPage.objects.create(page_title='Genética avícola')
        user = get_user_model().objects.create_superuser('admin-ge14', 'ge14@example.com', 'test')
        self.client.force_login(user)
        response = self.client.get(reverse('admin:genetica_geneticspage_change', args=[page.pk]))
        self.assertEqual(response.status_code, 200)
        form = response.context['adminform'].form
        self.assertIn('hero_image', form.fields)
        for field in migration.PAGE_REMOVED:
            self.assertNotIn(field, form.fields)
        for name in ('Cobb500', 'Ross'):
            line = GeneticLine.objects.create(name=name, summary='Resumen '+name, description='Interno', intro_text='Introducción '+name, cta_highlight=name)
            GeneticTechnicalSection.objects.create(title=name, genetic_line=line)
            GeneticFeature.objects.create(genetic_line=line, title='Tarjeta '+name, description='Texto '+name)
            response = self.client.get(reverse('admin:genetica_geneticline_change', args=[line.pk]))
            self.assertEqual(response.status_code, 200)
            self.assertNotIn('secondary_image', response.context['adminform'].form.fields)
            self.assertIn('brand_logo', response.context['adminform'].form.fields)
            self.assertIn('application', response.context['adminform'].form.fields)
        response = self.client.get('/genetica/')
        self.assertContains(response, 'Tarjeta Cobb500')
        self.assertContains(response, 'Tarjeta Ross')
        self.assertContains(response, 'Introducción Cobb500')
        self.assertContains(response, 'Introducción Ross')
        self.assertNotContains(response, 'genetics-feature-default.webp')
