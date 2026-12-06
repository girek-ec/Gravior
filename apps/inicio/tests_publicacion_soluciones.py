from types import SimpleNamespace
from unittest.mock import patch

from django.test import SimpleTestCase

from .views import solution_tabs


class SolutionTabsPublicationTests(SimpleTestCase):
    def setUp(self):
        self.enabled = SimpleNamespace(use_custom_solution_tabs=True)
        self.disabled = SimpleNamespace(use_custom_solution_tabs=False)

    def item(self, name, *, source_active=True, label=''):
        line = SimpleNamespace(name=name, summary='Resumen', application='Descripción',
                               brand_name='Marca', intro_image=None, is_active=source_active)
        return SimpleNamespace(genetic_line_id=1, genetic_line=line, product_id=None,
                               quality_area_id=None, label_override=label, title_override='',
                               text_override='', focus_override='', image_override=None, url_override='')

    @patch('apps.inicio.views.HomeSolutionTab.objects')
    def test_disabled_section_never_queries_tabs(self, manager):
        self.assertEqual(solution_tabs(self.disabled), [])
        self.assertEqual(solution_tabs(None), [])
        manager.filter.assert_not_called()

    @patch('apps.inicio.views.HomeSolutionTab.objects')
    def test_empty_section_has_no_automatic_fallback(self, manager):
        manager.filter.return_value.select_related.return_value.order_by.return_value = []
        self.assertEqual(solution_tabs(self.enabled), [])
        manager.filter.assert_called_once_with(is_active=True)

    @patch('apps.inicio.views.reverse', return_value='/genetica/')
    @patch('apps.inicio.views.HomeSolutionTab.objects')
    def test_all_active_tabs_in_order_and_inactive_source_hidden(self, manager, reverse):
        selected = [self.item(f'Línea {i}') for i in range(7)]
        selected.append(self.item('Oculta', source_active=False))
        selected.append(self.item('Original', label='Personalizada'))
        manager.filter.return_value.select_related.return_value.order_by.return_value = selected
        result = solution_tabs(self.enabled)
        self.assertEqual([tab['label'] for tab in result],
                         [f'Línea {i}' for i in range(7)] + ['Personalizada'])
        manager.filter.assert_called_once_with(is_active=True)
        manager.filter.return_value.select_related.return_value.order_by.assert_called_once_with('order', 'pk')
