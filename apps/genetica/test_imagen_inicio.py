from django.test import TestCase
from apps.inicio.models import HomePageContent, HomeSolutionTab
from apps.inicio.views import solution_tabs
from .models import GeneticLine


class ImagenGeneticaInicioTests(TestCase):
    def setUp(self):
        self.home = HomePageContent.get_current()
        self.home.use_custom_solution_tabs = True
        self.home.save(update_fields=['use_custom_solution_tabs'])
        self.line = GeneticLine.objects.create(
            name='Línea de prueba', summary='Resumen', description='Descripción',
            intro_image='genetics/lines/intro/prueba.webp', is_active=True)
        self.tab = HomeSolutionTab.objects.create(genetic_line=self.line, is_active=True)

    def test_usa_imagen_de_introduccion(self):
        self.assertEqual(solution_tabs(self.home)[0]['image'].name, self.line.intro_image.name)

    def test_conserva_prioridad_de_imagen_personalizada(self):
        self.tab.image_override = 'home/solutions/personalizada.webp'
        self.tab.save(update_fields=['image_override'])
        self.assertEqual(solution_tabs(self.home)[0]['image'].name, self.tab.image_override.name)

    def test_sin_imagen_no_rompe_inicio(self):
        self.line.intro_image = ''
        self.line.save(update_fields=['intro_image'])
        self.assertFalse(solution_tabs(self.home)[0]['image'])
