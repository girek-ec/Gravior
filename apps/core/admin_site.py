"""GRAVIOR | Menú principal de Django Admin numerado por página y sección.

Solo cambia nombres y orden VISUALES del índice y del menú lateral:
no altera modelos, rutas, formularios, permisos, datos ni miniaturas.
"""
from django.contrib.admin import AdminSite, ModelAdmin
from django.contrib.admin.apps import AdminConfig
from django.shortcuts import redirect
from django.urls import path, reverse

from .admin_editorial_organizado import SeccionesAdminMixin
from .seo_admin import SEOAdminMixin

# 00 = configuración transversal; 01–10 = páginas según el menú público;
# 11 = administración interna. Los nombres son SOLO etiquetas visibles.
APP_ORDER = [
    'core', 'inicio', 'empresa', 'genetica', 'calidad', 'productos',
    'infraestructura', 'equipo', 'aliados', 'actualidad', 'contacto', 'auth',
]
APP_LABELS = {
    'core': '00 · Configuración',
    'inicio': '01 · Inicio',
    'empresa': '02 · Nosotros',
    'genetica': '03 · Genética',
    'calidad': '04 · Calidad y bioseguridad',
    'productos': '05 · Productos',
    'infraestructura': '06 · Instalaciones',
    'equipo': '07 · Equipo',
    'aliados': '08 · Aliados',
    'actualidad': '09 · Actualidad',
    'contacto': '10 · Contacto',
    'auth': '11 · Usuarios y permisos',
}

# Ordenado por su primera sección visible; los modelos compartidos aparecen
# solo una vez, dentro de su aplicación original. IN identifica tanto Inicio
# como Instalaciones en el HTML actual, pero las páginas quedan separadas.
MODEL_ORDER = {
    'core': ['SiteConfiguration', 'CorporateEmail', 'SocialNetwork', 'CallToAction'],
    'inicio': ['HeroSlide', 'HomePageContent', 'Differential', 'Statistic',
               'HomeSolutionTab', 'ProcessStep', 'HomeTestimonial'],
    'empresa': ['AboutPage', 'CorporateValue'],
    'genetica': ['GeneticsPage', 'GeneticLine', 'GeneticTechnicalSection',
                'GeneticTechnicalItem', 'GeneticDocument', 'GeneticFeature'],
    'calidad': ['QualityPage', 'QualityArea', 'QualityStep'],
    'productos': ['ProductCatalogSEO', 'Product', 'ProductFeature', 'ProductCategory', 'ProductDocument'],
    'infraestructura': ['FacilityPage', 'FacilityCategory', 'Facility',
                       'FacilityGallery', 'FacilityAccordionItem', 'FacilityMetric'],
    'equipo': ['TeamPage', 'TeamMember'],
    'aliados': ['PartnerPage', 'Partner'],
    'actualidad': ['NewsPage', 'PDFDocument', 'PostCategory', 'Post'],
    'contacto': ['ContactPage', 'ContactReason', 'ContactMessage'],
    'auth': ['Group', 'User'],
}

# Los códigos corresponden al mapa de secciones de las plantillas revisadas.
# Solo se renombra el texto del menú; el nombre técnico y las URL no cambian.
MODEL_LABELS = {
    'core': {
        'SiteConfiguration': 'CG-01–05 · Configuración general',
        'CorporateEmail': 'CG-06 · Correos corporativos',
        'SocialNetwork': 'CG-07 · Redes sociales',
        'CallToAction': 'CG-08 · Llamados a la acción',
    },
    'inicio': {
        'HeroSlide': 'IN-01 · Slider principal',
        'HomePageContent': 'IN-02–09 · Contenido de Inicio',
        'Differential': 'IN-04 · Diferenciales',
        'Statistic': 'IN-04 · Indicadores',
        'HomeSolutionTab': 'IN-05 · Pestañas de soluciones',
        'ProcessStep': 'IN-07 · Proceso de trabajo',
        'HomeTestimonial': 'IN-09 · Testimonios',
    },
    'empresa': {
        'AboutPage': 'NO-01–05 · Contenido de Nosotros',
        'CorporateValue': 'NO-04 · Valores corporativos',
    },
    'genetica': {
        'GeneticsPage': 'GE-01–03 · Contenido de Genética',
        'GeneticLine': 'GE-02/05/06 · Líneas genéticas',
        'GeneticTechnicalSection': 'GE-03 · Pestañas técnicas',
        'GeneticTechnicalItem': 'GE-03 · Contenidos técnicos',
        'GeneticDocument': 'GE-03 · Documentos técnicos',
        'GeneticFeature': 'GE-05 · Características genéticas',
    },
    'calidad': {
        'QualityPage': 'CA-01–03 · Contenido de Calidad',
        'QualityArea': 'CA-03 · Áreas de bioseguridad',
        'QualityStep': 'CA-03 · Etapas por área',
    },
    'productos': {
        'ProductCatalogSEO': 'PR-SEO · Metadatos de Productos',
        'Product': 'PR-01–03 · Productos',
        'ProductFeature': 'PR-02–03 · Características',
        'ProductCategory': 'PR-03 · Categorías',
        'ProductDocument': 'PR-03 · Documentos',
    },
    'infraestructura': {
        'FacilityPage': 'IN-01–06 · Contenido de Instalaciones',
        'FacilityCategory': 'IN-04 · Categorías de instalaciones',
        'Facility': 'IN-04 · Instalaciones',
        'FacilityGallery': 'IN-04 · Galería de instalaciones',
        'FacilityAccordionItem': 'IN-04 · Apartados de instalaciones',
        'FacilityMetric': 'IN-04 · Indicadores de instalaciones',
    },
    'equipo': {
        'TeamPage': 'EQ-01–03 · Contenido del Equipo',
        'TeamMember': 'EQ-03 · Integrantes del equipo',
    },
    'aliados': {
        'PartnerPage': 'AL-01–03 · Contenido de Aliados',
        'Partner': 'AL-03 · Aliados estratégicos',
    },
    'actualidad': {
        'NewsPage': 'AC-01–03 · Contenido de Actualidad',
        'PDFDocument': 'AC-02 · Documentos PDF',
        'PostCategory': 'AC-03 · Categorías de noticias',
        'Post': 'AC-03 · Noticias y artículos',
    },
    'contacto': {
        'ContactPage': 'CO-01–05 · Contenido de Contacto',
        'ContactReason': 'CO-04 · Motivos de consulta',
        'ContactMessage': 'CO-04 · Mensajes recibidos',
    },
    'auth': {
        'Group': '11.01 · Grupos',
        'User': '11.02 · Usuarios',
    },
}


class GraviorAdminSite(AdminSite):
    site_header = 'GRAVIOR · Administración del sitio web'
    site_title = 'GRAVIOR · Administración'
    index_title = 'Contenido del sitio por página y sección'

    def register(self, model_or_iterable, admin_class=None, **options):
        # @admin.register entrega una tupla de modelos; separar para habilitar SEO por modelo.
        if isinstance(model_or_iterable, (tuple, list, set)):
            for model in model_or_iterable:
                self.register(model, admin_class=admin_class, **options)
            return
        # Conserva el administrador editorial y los permisos de cada modelo.
        base = admin_class or ModelAdmin
        model = model_or_iterable
        if getattr(model, '_meta', None) and model._meta.label in {
            'inicio.HomePageContent', 'empresa.AboutPage', 'genetica.GeneticsPage',
            'calidad.QualityPage', 'productos.ProductCatalogSEO', 'infraestructura.FacilityPage',
            'equipo.TeamPage', 'aliados.PartnerPage', 'actualidad.NewsPage',
            'actualidad.Post', 'contacto.ContactPage',
        } and not issubclass(base, SEOAdminMixin):
            base = type(f'{base.__name__}ConSEO', (SEOAdminMixin, base),
                        {'__module__': base.__module__})
        if not issubclass(base, SeccionesAdminMixin):
            base = type(f'{base.__name__}Organizado', (SeccionesAdminMixin, base),
                        {'__module__': base.__module__})
        return super().register(model_or_iterable, admin_class=base, **options)

    def get_urls(self):
        # Las antiguas direcciones editoriales redirigen al administrador.
        return [
            path('contenido-web/', self.admin_view(self.editor_redirect),
                 name='gravior_content_web'),
            path('mapa-contenidos/', self.admin_view(self.editor_redirect),
                 name='gravior_content_map'),
        ] + super().get_urls()

    def editor_redirect(self, request):
        return redirect(reverse('admin:index'))

    def get_app_list(self, request, app_label=None):
        app_list = super().get_app_list(request, app_label)
        for app in app_list:
            label = app['app_label']
            original_order = MODEL_ORDER.get(label, [])
            names = MODEL_LABELS.get(label, {})
            # Django usa `name` al pintar el índice y el menú lateral.
            # No se modifican `object_name`, `admin_url`, `add_url` ni permisos.
            for model in app['models']:
                model['name'] = names.get(model['object_name'], model['name'])
            app['models'].sort(key=lambda model: (
                original_order.index(model['object_name'])
                if model['object_name'] in original_order else len(original_order),
                model['name'],
            ))
            app['name'] = APP_LABELS.get(label, app['name'])
        return sorted(app_list, key=lambda app: (
            APP_ORDER.index(app['app_label'])
            if app['app_label'] in APP_ORDER else len(APP_ORDER),
            app['name'],
        ))


class GraviorAdminConfig(AdminConfig):
    default_site = 'apps.core.admin_site.GraviorAdminSite'
