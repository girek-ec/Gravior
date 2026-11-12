from io import StringIO
from django.core.management import call_command
from django.test import TestCase
from .models import GeneticDocument, GeneticFeature, GeneticsPage, GeneticTechnicalItem, GeneticTechnicalSection

class GeneticsScheduleTemplateTests(TestCase):
    def seed(self):
        output = StringIO()
        call_command('setup_cobb500', stdout=output)
        return output.getvalue()
    def test_setup_creates_schedule_content(self):
        self.seed()
        self.assertEqual(GeneticTechnicalSection.objects.filter(is_active=True).count(), 7)
        self.assertEqual(GeneticTechnicalItem.objects.filter(is_active=True).count(), 28)
        self.assertEqual(GeneticDocument.objects.filter(is_active=True).count(), 4)
        self.assertEqual(GeneticsPage.objects.count(), 1)
        self.assertEqual(GeneticFeature.objects.filter(is_active=True).count(), 6)
    def test_schedule_template_preserves_crafto_structure(self):
        self.seed()
        response = self.client.get('/genetica/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'event-style-03')
        self.assertContains(response, 'nav nav-tabs')
        self.assertContains(response, 'accordion accordion-style-02')
        self.assertContains(response, 'trainer-box')
        self.assertContains(response, 'counter-style-07')
        self.assertContains(response, 'data-to="4"')
        self.assertContains(response, 'data-to="7"')
        self.assertContains(response, 'Cobb500')
        self.assertContains(response, 'Documentos')
        self.assertContains(response, 'interactive-banner-style-04')
        self.assertContains(response, 'Genética Cobb500')
        self.assertContains(response, 'Características de la genética')
        self.assertContains(response, 'Eficiencia productiva')
    def test_template_uses_static_fallbacks_without_uploaded_page_images(self):
        self.seed()
        GeneticsPage.objects.update(hero_image='', intro_icon='', intro_image='')
        response = self.client.get('/genetica/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'genetics-hero.webp')
        self.assertContains(response, 'genetics-intro-icon.webp')
        self.assertContains(response, 'genetics-intro-main.webp')
        self.assertContains(response, 'genetics-item-default.webp')
        self.assertContains(response, 'genetics-line-main.webp')
        self.assertContains(response, 'genetics-line-support.webp')
        self.assertContains(response, 'genetics-feature-default.webp')
        self.assertContains(response, 'genetics-feature-icon-default.webp')
