
"""GRAVIOR | Vista pública de Instalaciones."""

from django.views.generic import TemplateView
from .public_context import installations_context


class FacilityListView(TemplateView):
    """Página pública de instalaciones de GRAVIOR."""

    template_name = 'gravior/instalaciones.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(installations_context())
        return context
