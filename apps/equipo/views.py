from django.views.generic import TemplateView
from .public_context import public_team_context


class TeamView(TemplateView):
    template_name = 'gravior/equipo.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(public_team_context())
        return context
