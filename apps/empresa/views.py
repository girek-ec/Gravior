from django.views.generic import TemplateView

from apps.core.views import SeoMixin
from apps.inicio.models import Differential, Statistic

from .models import AboutPage, CorporateValue, GroupBrand


class AboutView(SeoMixin, TemplateView):
    template_name = 'gravior/nosotros.html'

    def get_seo_object(self):
        return self.about

    def get_context_data(self, **kwargs):
        self.about = AboutPage.get_current()
        context = super().get_context_data(**kwargs)
        context.update(
            about=self.about,
            group_brands=(GroupBrand.objects.filter(is_active=True).exclude(image='').order_by('order', 'pk')
                          if self.about and self.about.show_group_brands else GroupBrand.objects.none()),
            corporate_values=CorporateValue.objects.filter(is_active=True),
            differentials=Differential.objects.filter(is_active=True, show_about=True),
            statistics=Statistic.objects.filter(is_active=True, show_about=True),
        )
        return context
