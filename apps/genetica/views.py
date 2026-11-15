from collections import defaultdict
from django.db.models import Count, Prefetch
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
        context['genetics_page'] = page
        lines = list(GeneticLine.objects.filter(is_active=True)
            .order_by('order', 'pk')
            .prefetch_related(Prefetch(
                'features', queryset=GeneticFeature.objects.filter(is_active=True)
                .order_by('order', 'pk'), to_attr='active_features',
            )))
        line_ids = [line.pk for line in lines]
        sections = list(
            GeneticTechnicalSection.objects.filter(is_active=True, genetic_line_id__in=line_ids)
            .order_by('order', 'pk')
            .prefetch_related(Prefetch(
                'items', queryset=GeneticTechnicalItem.objects.filter(is_active=True)
                .select_related('document').order_by('order', 'pk'), to_attr='active_items',
            ))
        )
        sections_by_line = defaultdict(list)
        for section in sections:
            sections_by_line[section.genetic_line_id].append(section)
        doc_counts = {
            row['genetic_line_id']: row['total']
            for row in GeneticDocument.objects.filter(
                is_active=True, genetic_line_id__in=line_ids
            ).values('genetic_line_id').annotate(total=Count('pk'))
        }
        blocks = []
        for line in lines:
            line_sections = sections_by_line.get(line.pk, [])
            if not line_sections:
                continue
            tabs = []
            for section in line_sections:
                entries = section.active_items
                for item in entries:
                    document = item.document
                    item.public_document_url = None
                    if (document is not None and document.is_active
                            and document.genetic_line_id == line.pk and document.file):
                        item.public_document_url = document.file.url
                tabs.append({'tab': section, 'entries': entries})
            # Solo COBB conserva opcionalmente el GE-02 anterior cuando los nuevos campos están vacíos.
            is_cobb = 'cobb' in (line.name + ' ' + line.brand_name).lower()
            legacy_text = page.intro_text if is_cobb else ''
            legacy_highlight = page.intro_highlight if is_cobb else ''
            legacy_icon = page.intro_icon if is_cobb else None
            legacy_image = page.intro_image if is_cobb else None
            blocks.append({
                'line': line,
                'tabs': tabs,
                'documents_count': doc_counts.get(line.pk, 0),
                'sections_count': len(tabs),
                'intro_text': line.intro_text or legacy_text or 'Información técnica y recomendaciones de manejo para',
                'intro_highlight': line.intro_highlight or legacy_highlight or line.name,
                'intro_icon': line.intro_icon or legacy_icon,
                'intro_image': line.intro_image or legacy_image,
                'counter_documents_label': line.counter_documents_label,
                'counter_sections_label': line.counter_sections_label,
                'features': line.active_features,
                'features_title': line.features_section_title or (
                    page.features_section_title if is_cobb else f'Características de {line.name}'
                ),
                'features_description': line.features_section_description or (
                    page.features_section_description if is_cobb
                    else f'Conoce los atributos y recomendaciones de manejo de {line.name}.'
                ),
                'cta_badge': line.cta_badge or page.cta_badge,
                'cta_prefix': line.cta_prefix or page.cta_prefix,
                'cta_highlight': line.cta_highlight or (
                    page.cta_highlight if is_cobb else line.name
                ),
                'cta_suffix': line.cta_suffix or page.cta_suffix,
                'cta_url': line.cta_url or page.cta_url or '/contacto/',
            })
        context['genetic_line_blocks'] = blocks
        # Compatibilidad con plantillas o inclusiones antiguas.
        context['genetic_tabs'] = [tab['tab'] for block in blocks for tab in block['tabs']]
        context['sections_count'] = len(context['genetic_tabs'])
        context['documents_count'] = sum(block['documents_count'] for block in blocks)
        context['featured_line'] = next((line for line in lines if line.is_featured), None)
        return context
