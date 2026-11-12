from django.db.models import Prefetch
from django.views.generic import TemplateView
from apps.core.views import SeoMixin
from .models import GeneticDocument, GeneticFeature, GeneticLine, GeneticsPage, GeneticTechnicalItem, GeneticTechnicalSection

class GeneticLineListView(SeoMixin, TemplateView):
    template_name = 'gravior/genetica.html'
    def get_page(self):
        if not hasattr(self, '_genetics_page'):
            self._genetics_page = GeneticsPage.get_current()
        return self._genetics_page
    def get_seo_object(self):
        return self.get_page()
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        page = self.get_page()
        tabs = GeneticTechnicalSection.objects.filter(is_active=True).select_related('genetic_line').prefetch_related(
            Prefetch('items', queryset=GeneticTechnicalItem.objects.filter(is_active=True).select_related('document'), to_attr='active_items')
        )
        context['genetics_page'] = page
        context['genetic_tabs'] = tabs
        context['documents_count'] = GeneticDocument.objects.filter(is_active=True).count()
        context['sections_count'] = tabs.count()
        featured_line = GeneticLine.objects.filter(is_active=True, is_featured=True).prefetch_related(
            Prefetch('features', queryset=GeneticFeature.objects.filter(is_active=True).order_by('order', 'pk'), to_attr='active_features')
        ).order_by('order', 'pk').first()
        context['featured_line'] = featured_line
        return context
