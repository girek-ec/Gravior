"""Admin principal GRAVIOR + panel editorial por pagina y seccion."""
from django.contrib.admin import AdminSite, ModelAdmin
from django.contrib.admin.apps import AdminConfig
from django.shortcuts import redirect
from django.urls import path, reverse

from . import content_web
from .admin_return import GraviorReturnMixin, link_section_sources

APP_ORDER = [
    'core', 'inicio', 'empresa', 'genetica', 'calidad', 'productos',
    'infraestructura', 'equipo', 'aliados', 'actualidad', 'contacto', 'auth',
]
MODEL_ORDER = {
    'core': ['SiteConfiguration', 'CorporateEmail', 'SocialNetwork', 'CallToAction'],
    'inicio': ['HeroSlide', 'Differential', 'Statistic', 'ProcessStep'],
    'empresa': ['AboutPage', 'CorporateValue'],
    'genetica': ['GeneticLine', 'GeneticFeature', 'GeneticDocument'],
    'calidad': ['QualityPage', 'QualityArea', 'QualityStep'],
    'productos': ['ProductCategory', 'Product', 'ProductFeature', 'ProductDocument'],
    'infraestructura': ['FacilityCategory', 'Facility', 'FacilityGallery'],
    'actualidad': ['PostCategory', 'Post'],
    'contacto': ['ContactReason', 'ContactMessage'],
}


class GraviorAdminSite(AdminSite):
    # GRAVIOR_NAV_PERSISTENTE_V1
    def register(self, model_or_iterable, admin_class=None, **options):
        # Cada ModelAdmin conserva sus metodos, permisos y campos.
        # El mixin se aplica al momento del registro: no necesita tocar admin.py.
        base = admin_class or ModelAdmin
        if not issubclass(base, GraviorReturnMixin):
            base = type(f'{base.__name__}GraviorNavigation',
                        (GraviorReturnMixin, base),
                        {'__module__': base.__module__})
        return super().register(model_or_iterable, admin_class=base, **options)

    site_header = 'Administración del sitio web'
    site_title = 'Administración del sitio web'
    index_title = 'Contenido del sitio'
    index_template = 'admin/gravior_index.html'

    def get_urls(self):
        # Rutas propias ANTES de las rutas normales y catch_all de Django.
        custom_urls = [
            path('contenido-web/', self.admin_view(self.content_web_index),
                 name='gravior_content_web'),
            path('contenido-web/<slug:slug>/', self.admin_view(self.content_web_page),
                 name='gravior_cw_page'),
            path('contenido-web/<slug:slug>/<slug:number>/', self.admin_view(self.content_web_section),
                 name='gravior_cw_section'),
            path('mapa-contenidos/', self.admin_view(self.old_content_map_redirect),
                 name='gravior_content_map'),
        ]
        return custom_urls + super().get_urls()

    def content_web_index(self, request):
        return content_web.index_view(self, request)

    def content_web_page(self, request, slug):
        return content_web.page_view(self, request, slug)

    def content_web_section(self, request, slug, number):
        return link_section_sources(content_web.section_view(self, request, slug, number), slug, number)

    def old_content_map_redirect(self, request):
        # Conserva marcadores existentes del mapa que fue reemplazado.
        return redirect(reverse('admin:gravior_content_web'))

    def get_app_list(self, request, app_label=None):
        app_list = super().get_app_list(request, app_label)
        def app_key(app):
            label = app['app_label']
            return APP_ORDER.index(label) if label in APP_ORDER else len(APP_ORDER)
        for app in app_list:
            order = MODEL_ORDER.get(app['app_label'])
            if order:
                app['models'].sort(
                    key=lambda model: order.index(model['object_name'])
                    if model['object_name'] in order else len(order)
                )
        return sorted(app_list, key=app_key)


class GraviorAdminConfig(AdminConfig):
    default_site = 'apps.core.admin_site.GraviorAdminSite'
