from django.views.generic import TemplateView
from .models import FacilityCategory
from .public_context import installations_context

class FacilityListView(TemplateView):
    """Seis tarjetas de categorías, administradas en un único lugar."""
    template_name = 'gravior/instalaciones.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        categories = list(FacilityCategory.objects.filter(is_active=True).order_by('order', 'pk'))
        for category in categories:
            # Compatibilidad temporal con la plantilla Crafto previa,
            # que esperaba objetos Facility con un FK category.
            category.category = category
            category.title = category.title or category.name
            category.active_gallery = []
            category.public_location = ''
            category.is_featured = False
            category.icon_image = None
        context.update(installations_context())
        context['facilities'] = categories
        context['facility_categories'] = categories
        return context
