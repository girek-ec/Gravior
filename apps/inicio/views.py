from django.urls import reverse
from django.views.generic import TemplateView

from apps.calidad.views import active_areas
from apps.empresa.models import AboutPage
from apps.equipo.models import TeamMember
from apps.genetica.models import GeneticLine
from apps.productos.views import active_products

from .models import Differential, HeroSlide, ProcessStep, Statistic, HomePageContent, HomeSolutionTab, HomeTestimonial

SOLUTION_TABS_MAX = 5
KNOWLEDGE_AREAS_MAX = 3


def solution_tabs(home_sections=None):
    """IN-05: conmutación segura; por defecto la sección conserva el orden anterior."""
    configured = []
    if home_sections is not None and home_sections.use_custom_solution_tabs:
        configured = list(HomeSolutionTab.objects.select_related(
            'genetic_line', 'product__category', 'quality_area').order_by('order', 'pk'))
    if configured:
        tabs = []
        for item in configured:
            if not item.is_active:
                continue
            if item.genetic_line_id and item.genetic_line and item.genetic_line.is_active:
                line = item.genetic_line
                base = dict(label=line.name, title=line.summary, text=line.application,
                            focus=line.brand_name, image=line.main_image,
                            url=reverse('genetica:index'))
            elif item.product_id and item.product and item.product.is_active:
                product = item.product
                category = getattr(product, 'category', None)
                url = reverse('productos:index')
                if category:
                    url += f'?categoria={category.slug}'
                base = dict(label=product.name, title=product.summary,
                            text=product.description, focus=category.name if category else '',
                            image=product.main_image, url=url)
            elif item.quality_area_id and item.quality_area and item.quality_area.is_active:
                area = item.quality_area
                base = dict(label=area.name, title=area.description, text='', focus='',
                            image=area.image, url=reverse('calidad:index'))
            else:
                continue
            tabs.append(dict(
                label=item.label_override or base['label'],
                title=item.title_override or base['title'],
                text=item.text_override or base['text'],
                focus=item.focus_override or base['focus'],
                image=item.image_override or base['image'],
                url=item.url_override or base['url'],
            ))
            if len(tabs) >= SOLUTION_TABS_MAX:
                break
        return tabs

    # Compatibilidad total con el sitio actual hasta configurar la primera pestaña.
    tabs = []
    for line in GeneticLine.objects.filter(is_active=True, is_featured=True):
        tabs.append({
            'label': line.name, 'title': line.summary, 'text': line.application,
            'focus': line.brand_name, 'image': line.main_image, 'url': reverse('genetica:index'),
        })
    for product in active_products().filter(is_featured=True):
        tabs.append({
            'label': product.name, 'title': product.summary, 'text': product.description,
            'focus': product.category.name, 'image': product.main_image,
            'url': f"{reverse('productos:index')}?categoria={product.category.slug}",
        })
    for area in active_areas()[:max(SOLUTION_TABS_MAX - len(tabs), 0)]:
        tabs.append({
            'label': area.name, 'title': area.description, 'text': '',
            'focus': '', 'image': area.image, 'url': reverse('calidad:index'),
        })
    return tabs[:SOLUTION_TABS_MAX]


def knowledge_areas_for_home(home_sections):
    """IN-06: selección manual de 1 a 3 áreas o compatibilidad con lista previa."""
    if home_sections is not None:
        picks = (home_sections.knowledge_area_1, home_sections.knowledge_area_2,
                 home_sections.knowledge_area_3)
        if any(area is not None for area in picks):
            chosen = []
            seen = set()
            for area in picks:
                if area is not None and area.is_active and area.pk not in seen:
                    chosen.append(area)
                    seen.add(area.pk)
            return chosen
    return list(active_areas()[:KNOWLEDGE_AREAS_MAX])

class HomeView(TemplateView):
    template_name = 'gravior/index.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        home_sections = HomePageContent.get_current()
        marquee_messages = (
            (home_sections.marquee_message_1, home_sections.marquee_message_2, home_sections.marquee_message_3)
            if home_sections else
            ('Genética avícola de alto valor', 'Calidad y bioseguridad', 'Confianza y respaldo técnico')
        )
        context.update(
            home_sections=home_sections,
            marquee_messages=marquee_messages,
            hero_slides=HeroSlide.objects.filter(is_active=True),
            differentials=Differential.objects.filter(is_active=True, show_home=True),
            statistics=Statistic.objects.filter(is_active=True, show_home=True),
            process_steps=ProcessStep.objects.filter(is_active=True),
            about=AboutPage.get_current(),
            solution_tabs=solution_tabs(home_sections),
            knowledge_areas=knowledge_areas_for_home(home_sections),
            featured_team=TeamMember.objects.filter(is_active=True, is_featured=True).order_by('order', 'pk')[:3],
            team_marquee_messages=(
                (home_sections.team_marquee_1, home_sections.team_marquee_2, home_sections.team_marquee_3)
                if home_sections else
                ('Genética que impulsa el futuro avícola.',
                 'Calidad y bioseguridad para producir con confianza.',
                 'Conocimiento técnico al servicio del productor.')
            ),
            home_testimonials=(
                HomeTestimonial.objects.filter(is_active=True, publication_authorized=True).order_by('order', 'pk')
                if home_sections and home_sections.show_testimonials else
                HomeTestimonial.objects.none()
            ),
        )
        return context
