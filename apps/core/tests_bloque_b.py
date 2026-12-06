import shutil
import tempfile
from io import StringIO

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.db.models import ProtectedError
from django.test import TestCase, override_settings
from django.urls import reverse

from apps.calidad.models import QualityArea, QualityPage, QualityStep
from apps.empresa.models import AboutPage, CorporateValue
from apps.genetica.models import (GeneticDocument, GeneticFeature, GeneticLine, GeneticsPage,
                                   GeneticTechnicalItem, GeneticTechnicalSection)

from .validators import validate_pdf_signature


class TempMediaMixin:
    def setUp(self):
        super().setUp()
        media = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, media, ignore_errors=True)
        override = override_settings(MEDIA_ROOT=media)
        override.enable()
        self.addCleanup(override.disable)

    def seed(self, *args):
        out = StringIO()
        call_command('seed_bloque_b', *args, stdout=out)
        return out.getvalue()


class SeedBloqueBTests(TempMediaMixin, TestCase):
    def test_seed_loads_every_model(self):
        self.seed()
        self.assertEqual(AboutPage.objects.count(), 1)
        self.assertEqual(QualityPage.objects.count(), 1)
        self.assertEqual(GeneticsPage.objects.count(), 1)
        self.assertGreaterEqual(CorporateValue.objects.count(), 3)
        self.assertEqual(GeneticLine.objects.count(), 1)
        self.assertEqual(GeneticLine.objects.get().features.count(), 6)
        self.assertEqual(GeneticLine.objects.get().documents.count(), 4)
        self.assertEqual(GeneticTechnicalSection.objects.filter(is_active=True).count(), 7)
        self.assertEqual(GeneticTechnicalItem.objects.filter(is_active=True).count(), 28)
        self.assertEqual(QualityArea.objects.count(), 7)
        self.assertTrue(all(area.steps.count() >= 3 for area in QualityArea.objects.all()))

    def test_visible_texts_are_not_blank(self):
        self.seed()
        about = AboutPage.objects.get()
        for field in ('page_title', 'intro', 'company_description', 'purpose', 'vision', 'value_proposition',
                      'vision_section_label', 'solutions_button_text', 'video_button_text', 'work_title',
                      'work_description', 'why_label', 'why_title', 'client_commitment', 'team_title',
                      'team_button_text', 'seo_title', 'seo_description'):
            self.assertTrue(getattr(about, field), field)
        genetics_page = GeneticsPage.objects.get()
        for field in ('page_title', 'headline', 'seo_title', 'seo_description'):
            self.assertTrue(getattr(genetics_page, field), field)
        line = GeneticLine.objects.get(brand_name='Cobb')
        for field in ('intro_text', 'intro_highlight', 'counter_documents_label', 'counter_sections_label', 'cta_badge', 'cta_prefix', 'cta_highlight', 'cta_suffix', 'cta_url', 'features_section_title', 'features_section_description'):
            self.assertTrue(getattr(line, field), field)
        page = QualityPage.objects.get()
        for field in ('page_title', 'intro', 'description', 'quality_commitment', 'biosecurity_approach',
                      'cta_text', 'cta_url', 'seo_title', 'seo_description'):
            self.assertTrue(getattr(page, field), field)

    def test_cobb_documents_are_official_seed_assets(self):
        self.seed()
        cobb = GeneticLine.objects.get(brand_name='Cobb')
        self.assertEqual(cobb.name, 'Cobb500')
        self.assertFalse(cobb.brand_logo)
        self.assertEqual(cobb.documents.count(), 4)
        for document in cobb.documents.all():
            with document.file.open('rb') as fh:
                self.assertEqual(fh.read(5), b'%PDF-')

    def test_idempotent_and_fill_blanks(self):
        self.seed()
        about = AboutPage.objects.get()
        about.work_description = ''
        about.vision = 'Visión del cliente'
        about.save()
        line = GeneticLine.objects.get(name='Cobb500')
        line.name = 'Nombre editado'
        line.save()
        GeneticFeature.objects.filter(title='Uniformidad').update(description='')
        QualityStep.objects.filter(title='Ventilación').update(number='')

        self.seed()
        self.assertEqual(GeneticLine.objects.count(), 1)
        self.assertEqual(AboutPage.objects.get().work_description, '')

        output = self.seed('--fill-blanks')
        about = AboutPage.objects.get()
        self.assertTrue(about.work_description)
        self.assertEqual(about.vision, 'Visión del cliente')
        self.assertEqual(QualityStep.objects.get(title='Ventilación').number, '02')
        self.assertIn('work_description', output)
        self.assertTrue(GeneticFeature.objects.get(title='Uniformidad').description)
        self.assertEqual(GeneticLine.objects.count(), 1)
        self.assertIn('No había campos vacíos', self.seed('--fill-blanks'))


class BlockBModelTests(TempMediaMixin, TestCase):
    def test_singletons_reject_second_instance(self):
        self.seed()
        with self.assertRaises(ValidationError):
            AboutPage(page_title='Otra').full_clean()
        with self.assertRaises(ValidationError):
            QualityPage(page_title='Otra').full_clean()
        with self.assertRaises(ValidationError):
            GeneticsPage(page_title='Otra').full_clean()

    def test_slugs_are_generated_unique_and_stable(self):
        area = QualityArea.objects.create(name='Área técnica', description='x')
        twin = QualityArea.objects.create(name='Área técnica', description='y')
        self.assertEqual(area.slug, 'area-tecnica')
        self.assertEqual(twin.slug, 'area-tecnica-2')
        area.name = 'Otro nombre'
        area.save()
        self.assertEqual(area.slug, 'area-tecnica')

    def test_documents_protect_their_line_and_features_cascade(self):
        self.seed()
        line = GeneticLine.objects.get(name='Cobb500')
        with self.assertRaises(ProtectedError):
            line.delete()
        line.documents.all().delete()
        line.delete()
        self.assertFalse(GeneticFeature.objects.filter(genetic_line_id=line.pk).exists())

    def test_pdf_signature_validator(self):
        with self.assertRaises(ValidationError):
            validate_pdf_signature(SimpleUploadedFile('falso.pdf', b'no es un pdf'))
        validate_pdf_signature(SimpleUploadedFile('ok.pdf', b'%PDF-1.4 contenido'))


class BlockBAdminTests(TempMediaMixin, TestCase):
    def setUp(self):
        super().setUp()
        user = get_user_model().objects.create_superuser('admin-b', 'b@example.com', 'x')
        self.client.force_login(user)

    def test_changelists_and_forms_load(self):
        self.seed()
        for name in ('empresa_corporatevalue', 'genetica_geneticline', 'genetica_geneticfeature',
                     'genetica_geneticdocument', 'genetica_genetictechnicalsection',
                     'genetica_genetictechnicalitem', 'calidad_qualityarea', 'calidad_qualitystep'):
            with self.subTest(name=name):
                self.assertEqual(self.client.get(reverse(f'admin:{name}_changelist')).status_code, 200)
                self.assertEqual(self.client.get(reverse(f'admin:{name}_add')).status_code, 200)

    def test_inlines(self):
        self.seed()
        line = GeneticLine.objects.first()
        response = self.client.get(reverse('admin:genetica_geneticline_change', args=[line.pk]))
        models = [formset.formset.model for formset in response.context['inline_admin_formsets']]
        self.assertEqual(models, [GeneticFeature, GeneticDocument])
        section = GeneticTechnicalSection.objects.first()
        response = self.client.get(reverse('admin:genetica_genetictechnicalsection_change', args=[section.pk]))
        self.assertEqual([f.formset.model for f in response.context['inline_admin_formsets']], [GeneticTechnicalItem])
        area = QualityArea.objects.first()
        response = self.client.get(reverse('admin:calidad_qualityarea_change', args=[area.pk]))
        self.assertEqual([f.formset.model for f in response.context['inline_admin_formsets']], [QualityStep])

    def test_singleton_admin(self):
        for name, model in (('empresa_aboutpage', AboutPage), ('genetica_geneticspage', GeneticsPage), ('calidad_qualitypage', QualityPage)):
            model.objects.all().delete()
            with self.subTest(name=name):
                self.assertRedirects(self.client.get(reverse(f'admin:{name}_changelist')),
                                     reverse(f'admin:{name}_add'))
        self.seed()
        for name, model in (('empresa_aboutpage', AboutPage), ('genetica_geneticspage', GeneticsPage), ('calidad_qualitypage', QualityPage)):
            obj = model.objects.get()
            with self.subTest(name=name):
                self.assertRedirects(self.client.get(reverse(f'admin:{name}_changelist')),
                                     reverse(f'admin:{name}_change', args=[obj.pk]))
                self.assertEqual(self.client.get(reverse(f'admin:{name}_add')).status_code, 403)
                self.assertEqual(self.client.get(reverse(f'admin:{name}_delete', args=[obj.pk])).status_code, 403)

    def test_admin_groups_order(self):
        response = self.client.get(reverse('admin:index'))
        labels = [app['app_label'] for app in response.context['app_list']]
        self.assertEqual(labels[:5], ['core', 'inicio', 'empresa', 'genetica', 'calidad'])


class BlockBViewsTests(TempMediaMixin, TestCase):
    PAGES = ('/', '/nosotros/', '/genetica/', '/calidad-bioseguridad/')

    def test_pages_with_empty_tables(self):
        for path in self.PAGES:
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)
        self.assertNotContains(self.client.get('/calidad-bioseguridad/'), 'interactive-banner-style-04')
        self.assertNotContains(self.client.get('/genetica/'), 'interactive-banner-style-04')
        self.assertNotContains(self.client.get('/nosotros/'), 'rotate-box-style-01')

    def test_pages_with_seeded_content(self):
        self.seed()
        about = AboutPage.objects.get()
        response = self.client.get('/nosotros/')
        self.assertContains(response, about.value_proposition)
        self.assertContains(response, f'<title>{about.seo_title}</title>', html=True)
        self.assertContains(response, 'Sostenibilidad')

        response = self.client.get('/genetica/')
        self.assertContains(response, 'event-style-03')
        self.assertContains(response, 'nav nav-tabs')
        self.assertContains(response, 'Cobb500')
        self.assertContains(response, 'Incubación')
        self.assertContains(response, 'Recepción')
        self.assertContains(response, 'Nutrición')
        self.assertContains(response, 'Ambiente')
        self.assertContains(response, 'Bioseguridad')
        self.assertContains(response, 'Documentos')
        self.assertContains(response, 'Desarrollo óptimo de pollos de engorde')
        self.assertContains(response, 'Manejo de pollos de engorde Cobb')
        self.assertContains(response, 'data-to="4"')
        self.assertContains(response, 'data-to="7"')
        self.assertEqual(GeneticDocument.objects.filter(genetic_line__name='Cobb500', is_active=True).count(), 4)
        self.assertEqual(GeneticTechnicalSection.objects.filter(is_active=True).count(), 7)
        self.assertEqual(GeneticTechnicalItem.objects.filter(is_active=True).count(), 28)
        self.assertContains(response, '<article class="ge05-feature-card ')
        self.assertNotContains(response, 'interactive-banner-style-04')
        self.assertContains(response, 'Características de la genética')
        self.assertContains(response, 'Eficiencia productiva')
        self.assertContains(response, '.pdf')

        response = self.client.get('/calidad-bioseguridad/')
        self.assertContains(response, QualityPage.objects.get().description)
        self.assertContains(response, QualityArea.objects.filter(is_active=True).first().name)
        self.assertContains(response, 'interactive-banner-style-04')

        from apps.inicio.models import HomePageContent, HomeSolutionTab

        home = HomePageContent.get_current()
        home.use_custom_solution_tabs = True
        home.save()

        # Configurar manualmente las pestañas de IN-05.
        HomeSolutionTab.objects.create(
            genetic_line=GeneticLine.objects.get(name='Cobb500'),
            order=1, is_active=True
        )
        for order, area in enumerate(QualityArea.objects.filter(
                is_active=True).order_by('order', 'pk')[:4], start=2):
            HomeSolutionTab.objects.create(
                quality_area=area, order=order, is_active=True
            )

        response = self.client.get('/')
        self.assertContains(response, about.company_description)
        self.assertContains(response, 'id="tab_eight5"')
        self.assertContains(response, 'id="gravior-inicio-06"')
        self.assertNotContains(response, 'id="accordion-style-07"')
        self.assertEqual(len(response.context['solution_tabs']), 5)

    def test_inactive_elements_and_optional_fields(self):
        self.seed()
        GeneticFeature.objects.filter(title='Robustez').update(is_active=False)
        GeneticDocument.objects.update(is_active=False)
        QualityStep.objects.filter(title='Ventilación').update(is_active=False)
        AboutPage.objects.update(purpose='', vision='', secondary_image='', corporate_video_url='', seo_title='')
        QualityPage.objects.update(cta_text='', cta_url='')
        genetics = self.client.get('/genetica/')
        self.assertNotContains(genetics, 'Robustez')
        self.assertNotContains(genetics, '.pdf')
        self.assertNotContains(self.client.get('/calidad-bioseguridad/'), 'Ventilación')
        about = self.client.get('/nosotros/')
        self.assertEqual(about.status_code, 200)
        self.assertNotContains(about, 'cfXHhfNy7tU')
        self.assertContains(about, '/instalaciones/')
        self.assertContains(about, 'about-secondary.webp')
        self.assertNotContains(about, 'id="gravior-nosotros-03"')

    def test_corporate_video_url_replaces_mockup_video(self):
        self.seed()
        AboutPage.objects.update(corporate_video_url='https://www.youtube.com/watch?v=VIDEO_PROPIO')
        # El vídeo corporativo se presenta ahora en Inicio (sección 03).
        response = self.client.get('/')
        self.assertContains(response, 'VIDEO_PROPIO')
