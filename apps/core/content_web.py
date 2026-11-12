"""Panel editorial GRAVIOR.

Navegacion por pagina/seccion siguiendo el orden visual real de Crafto.
No redefine modelos, no migra datos y no modifica la web publica.
"""
from dataclasses import dataclass, field
from urllib.parse import urlencode

from django.apps import apps
from django.contrib import messages
from django.db import transaction
from django.db.models.fields.files import FieldFile
from django.contrib.admin.utils import quote
from django.contrib.staticfiles import finders
from django.forms import modelform_factory
from django.http import Http404
from django.shortcuts import redirect
from django.template.response import TemplateResponse
from django.templatetags.static import static
from django.urls import reverse


@dataclass(frozen=True)
class Source:
    model: str
    title: str
    fields: tuple = ()
    filter_by: tuple = ()
    singleton: bool = False
    badge: str = "Administrable"
    note: str = ""
    image: str = ""


@dataclass(frozen=True)
class Section:
    number: str
    title: str
    subtitle: str
    sources: tuple = ()
    static_text: tuple = ()
    static_images: tuple = ()
    note: str = ""
    anchor: str = ""


@dataclass(frozen=True)
class Page:
    slug: str
    title: str
    url_name: str
    sections: tuple = ()
    ready: bool = True
    models: tuple = ()


ABOUT = "empresa.AboutPage"

PAGES = (
    Page("inicio", "Inicio", "inicio:index", (
        Section("01", "Slider principal", "Portada, mensajes y botones de cada slide",
            sources=(Source("inicio.HeroSlide", "Slides de la portada", ("title", "eyebrow", "description", "desktop_image", "order", "is_active"), image="desktop_image"),),
            static_text=("Estructura Revolution Slider y controles de navegación." ,),
            note="Los slides se ordenan por el campo «orden»."),
        Section("02", "Franja de mensajes", "Tres frases breves en movimiento continuo",
            sources=(Source("inicio.HomePageContent", "Textos del carrusel", ("marquee_message_1", "marquee_message_2", "marquee_message_3"), singleton=True,
                    note="Editar estas tres frases modifica el carrusel de Inicio; se repiten automáticamente para mantener la animación."),),
            note="La velocidad, el diseño y la animación de Swiper permanecen intactos."),
        Section("03", "Sobre GRAVIOR", "Presentación corporativa y fotografía secundaria",
            sources=(Source(ABOUT, "Textos, imagen principal y video (compartidos con Nosotros)",
                            ("intro", "company_description", "main_image", "corporate_video_url"), singleton=True,
                            image="main_image", note="Texto e imagen principal compartidos con NO-01. El enlace de video es el mismo configurado en Nosotros."),
                     Source("inicio.HomePageContent", "Imagen secundaria exclusiva de Inicio", ("about_detail_image",),
                            singleton=True, image="about_detail_image",
                            note="Si no se carga, conserva la fotografía decorativa del archivo static/crafto/gravior/home/pollo.webp.")),
            static_text=("Etiqueta «Sobre GRAVIOR» y texto decorativo «AVICULTURA»", "Botón interno «Conoce más»"),
            static_images=("crafto/gravior/home/faviconv1.png", "crafto/gravior/home/pollo.webp"),
            note="Las animaciones Skrollr y data-anime se conservan. Si el video está vacío, el botón abre Instalaciones."),
        Section("04", "¿Por qué GRAVIOR?", "Encabezado, fotografía, tres diferenciales e indicadores",
            sources=(Source(ABOUT, "Etiqueta compartida con Nosotros", ("why_label",), singleton=True,
                            note="La etiqueta «¿Por qué GRAVIOR?» se comparte con la página Nosotros."),
                     Source("inicio.HomePageContent", "Texto e imagen exclusivos de esta sección",
                            ("why_heading", "why_support_image", "why_support_before", "why_support_emphasis"), singleton=True,
                            image="why_support_image", note="La imagen conserva el recurso de respaldo actual si no cargas ninguna."),
                     Source("inicio.Differential", "Tres diferenciales", ("title", "description", "icon_class", "show_home", "is_active"),
                            (("show_home", True),), image="image"),
                     Source("inicio.Statistic", "Indicadores corporativos", ("title", "value", "suffix", "show_home", "is_active"),
                            (("show_home", True),))),
            static_images=("crafto/gravior/home/respaldo-tecnico.png", "crafto/gravior/home/faviconv1.png", "crafto/gravior/home/sello.png"),
            note="Los diferenciales e indicadores conservan sus registros independientes; sus valores también pueden aparecer en Nosotros."),
        Section("05", "Soluciones / Pestañas", "Elegir y ordenar hasta cinco pestañas",
            sources=(Source("inicio.HomePageContent", "Activar selección manual de pestañas",
                            ("use_custom_solution_tabs",), singleton=True,
                            note="Primero crea y ordena las pestañas. Cuando estén listas, activa aquí su uso. Desactivado: se conserva el contenido anterior, sin cambios."),
                     Source("inicio.HomeSolutionTab", "Pestañas personalizadas (máximo cinco visibles)",
                            ("label_override", "title_override", "order", "is_active"), image="image_override",
                            note="Crea una pestaña y elige exactamente una línea genética, un producto o un área de calidad. Puedes cambiar solo su presentación en Inicio sin alterar la ficha original. Edita la ficha vinculada desde el selector de Django Admin.")),
            static_text=("Etiquetas de diseño: «Enfoque», «Conocer más» y frase de asesoría.",),
            note="El orden manual se activa SOLO desde el interruptor superior. Mientras esté desactivado, GRAVIOR sigue mostrando sus pestañas automáticas como hasta ahora."),
        Section("06", "Conocimiento aplicado", "Fotografías, video, textos y acordeón",
            sources=(Source("inicio.HomePageContent", "Fotografías y textos específicos de IN-06",
                            ("knowledge_label", "knowledge_heading", "knowledge_main_image",
                             "knowledge_video_image", "knowledge_video_url", "knowledge_icon_image",
                             "knowledge_card_title", "knowledge_card_label",
                             "knowledge_area_1", "knowledge_area_2", "knowledge_area_3"),
                            singleton=True, image="knowledge_main_image",
                            note="Selecciona hasta tres áreas en orden. Sin seleccionar ninguna, aparecen las tres primeras activas del modelo Calidad. El video no se muestra hasta que indiques un enlace oficial."),
                     Source("calidad.QualityArea", "Editar los textos de las áreas del acordeón",
                            ("name", "description", "order", "is_active"), image="image")),
            static_text=("Palabra gigante decorativa «PRODUCCIÓN»; icono de ubicación y animaciones Crafto.",),
            static_images=("crafto/images/gravior/home/field-main.jpg",
                           "crafto/images/gravior/home/field-video.jpg",
                           "crafto/images/gravior/home/field-icon.jpg"),
            note="Las tres imágenes actuales permanecen como respaldo mientras no se suban fotografías al administrador."),
        Section("07", "Proceso de trabajo", "Diagnóstico, estrategia y acompañamiento",
            sources=(Source("inicio.ProcessStep", "Etapas del proceso", ("number", "title", "description", "order", "is_active")),
                     Source("core.CallToAction", "Botón del proceso (home_process)", ("title", "text", "button_text", "button_url", "is_active"), (("code", "home_process"),), singleton=True,
                            note="Se modifica solo el registro con código home_process.")),
            static_text=("Iconos y estructura de las tarjetas." ,),
            note="Si falta el CTA home_process, se puede crear desde el administrador de llamados a la acción."),
        Section("08", "Equipo y lemas", "Integrantes reales y franja de mensajes",
            sources=(Source("inicio.HomePageContent", "Encabezado, imagen y mensajes animados de IN-08",
                            ("team_label", "team_heading", "team_decoration_image",
                             "team_marquee_1", "team_marquee_2", "team_marquee_3"),
                            singleton=True, image="team_decoration_image",
                            note="Los tres lemas continúan animados incluso si aún no hay integrantes destacados."),
                     Source("equipo.TeamMember", "Integrantes reales destacados (máximo tres)",
                            ("name", "position", "specialty", "is_featured", "is_active", "order"),
                            (("is_featured", True), ("is_active", True)), image="photo",
                            note="Editar nombres, biografía y foto en el registro del equipo. Solo perfiles autorizados; sin estrellas ficticias.")),
            note="Si no hay integrantes activos y destacados, se ocultan sus fichas; la franja de lemas sigue visible."),
        Section("09", "Experiencias y confianza", "Testimonios auténticos, autorizados y opcionales",
            sources=(Source("inicio.HomePageContent", "Título y control de publicación IN-09",
                            ("show_testimonials", "testimonials_label", "testimonials_heading", "testimonials_summary"),
                            singleton=True,
                            note="Inicia desactivada. Para mostrarla, registra testimonios autorizados y activa este control."),
                     Source("inicio.HomeTestimonial", "Testimonios comerciales autorizados",
                            ("person_name", "company", "publication_authorized", "is_active", "order"),
                            image="photo", note="Solo se publican con autorización verificada, activos y con IN-09 activado.")),
            note="No se muestran datos ficticios, estrellas, logotipos de reseñas ni imágenes de placehold.co. La sección se oculta si falta autorización."),
    )),
    Page("nosotros", "Nosotros", "empresa:index", (
        Section("01", "Cabecera", "Título e imagen de la portada de Nosotros",
            sources=(Source(ABOUT, "Cabecera de Nosotros", ("page_title", "intro", "main_image"), singleton=True, image="main_image",
                note="«intro» y «main_image» también se muestran en IN-03."),),
            note="La etiqueta/imagen compartidas se editan una vez, no se duplican."),
        Section("02", "Nuestra visión", "Propuesta de valor, fotografía y botones",
            sources=(Source(ABOUT, "Visión y propuesta de valor", ("vision_section_label", "value_proposition", "vision", "secondary_image", "solutions_button_text", "video_button_text", "corporate_video_url"), singleton=True, image="secondary_image"),),
            static_images=("crafto/images/gravior/about/about-decoration-01.webp",),
            note="Las direcciones de botones internos permanecen controladas por la plantilla."),
        Section("03", "Propósito institucional", "Frase de propósito y gráfica decorativa",
            sources=(Source(ABOUT, "Propósito", ("purpose",), singleton=True),),
            static_images=("crafto/images/gravior/about/about-purpose-decoration.webp", "crafto/images/gravior/about/about-purpose-graphic.webp"),
            note="Si el campo Propósito está vacío, esta sección no se muestra."),
        Section("04", "Lo que hacemos", "Título, introducción y tarjetas de valores",
            sources=(Source(ABOUT, "Cabecera de la sección", ("work_title", "work_description"), singleton=True),
                     Source("empresa.CorporateValue", "Tarjetas de Lo que hacemos", ("name", "description", "order", "is_active"), image="image")),
            note="Las tarjetas se administran por separado, desde CorporateValue."),
        Section("05", "¿Por qué GRAVIOR?", "Fotografía, compromiso y diferenciales",
            sources=(Source(ABOUT, "Presentación y fotografía", ("why_label", "why_title", "client_commitment", "why_image"), singleton=True, image="why_image"),
                     Source("inicio.Differential", "Diferenciales compartidos", ("title", "description", "show_about", "is_active"), (("show_about", True),), image="image"),
                     Source("core.CallToAction", "Botón de contacto (about_contact)", ("title", "button_text", "button_url", "is_active"), (("code", "about_contact"),), singleton=True)),
            static_images=("crafto/images/gravior/about/about-why-decoration.webp",),
            note="Los diferenciales pueden compartirse con IN-04 si show_home y show_about están activados."),
        Section("06", "Indicadores", "Cifras de trayectoria y actividad",
            sources=(Source("inicio.Statistic", "Indicadores de Nosotros", ("title", "value", "prefix", "suffix", "show_about", "is_active"), (("show_about", True),)),),
            note="Los valores se comparten con IN-04 si muestran Inicio y Nosotros."),
        Section("07", "Banner del equipo", "Imagen panorámica, mensaje y botón",
            sources=(Source(ABOUT, "Banner del equipo", ("team_title", "team_button_text", "team_banner_image"), singleton=True, image="team_banner_image"),
                     Source("core.SiteConfiguration", "Isotipo global", ("isotype",), singleton=True, image="isotype")),
            static_images=("crafto/images/gravior/about/about-team-decoration.webp",),
            note="El enlace del botón conduce a Equipo."),
    )),
    # GRAVIOR_FASE7_GENETICA: seis secciones según orden visual real.
    Page("genetica", "Genética", "genetica:index", (
        Section("01", "Cabecera", "Título, mensaje y fotografía de portada",
            sources=(Source("genetica.GeneticsPage", "Cabecera de Genética",
                            ("page_title", "headline", "hero_image"), singleton=True, image="hero_image"),),
            static_images=("crafto/gravior/genetics/genetics-hero.webp",),
            note="La imagen cargada desde media reemplaza la imagen de respaldo de Crafto."),
        Section("02", "Introducción e indicadores", "Texto, icono, foto y dos cifras automáticas",
            sources=(Source("genetica.GeneticsPage", "Presentación e indicadores",
                            ("intro_icon", "intro_text", "intro_highlight", "intro_image",
                             "counter_documents_label", "counter_sections_label"), singleton=True, image="intro_image",
                            note="Los valores se calculan automáticamente: PDFs activos y pestañas técnicas activas."),
                     Source("genetica.GeneticDocument", "PDFs que se incluyen en el contador",
                            ("title", "genetic_line", "document_type", "is_active", "order"))),
            static_images=("crafto/gravior/genetics/genetics-intro-icon.webp",
                           "crafto/gravior/genetics/genetics-intro-main.webp"),
            note="Los dos valores numéricos no son editables: se calculan a partir de los registros."),
        Section("03", "Pestañas y documentación técnica", "Pestañas, acordeón, fichas, imágenes y PDFs",
            sources=(Source("genetica.GeneticsPage", "Imagen decorativa GE-03",
                            ("technical_decoration_image",), singleton=True, image="technical_decoration_image",
                            note="Opcional; imagen estática de respaldo cuando no se sube otra."),
                     Source("genetica.GeneticTechnicalSection", "Pestañas técnicas, en orden",
                            ("title", "genetic_line", "order", "is_active"),
                            note="Las pestañas activas aparecen en orden; cada pestaña agrupa sus fichas."),
                     Source("genetica.GeneticTechnicalItem", "Fichas de las pestañas",
                            ("section", "label", "title", "badge_text", "source_name", "source_role",
                             "description", "image", "document", "order", "is_active"), image="image",
                            note="La ficha solo aparece si está activa y su pestaña también. La foto tiene un respaldo static."),
                     Source("genetica.GeneticDocument", "Archivos técnicos relacionados",
                            ("title", "genetic_line", "document_type", "file", "order", "is_active"),
                            note="Vincula un PDF autorizado a una ficha desde el campo Documento.")),
            static_text=("Estructura de acordeón de Crafto, icono y animación parallax.",),
            static_images=("crafto/gravior/genetics/genetics-decoration.webp",
                           "crafto/gravior/genetics/genetics-item-default.webp"),
            note="Se mantiene la ancla #genetica-tecnica usada por el botón Ver documentación."),
        Section("04", "Línea genética destacada", "Fotografía principal, marca, resumen y botones",
            sources=(Source("genetica.GeneticsPage", "Títulos, botones, texto de respaldo y decoración",
                            ("line_section_label", "line_section_title", "line_primary_button_text",
                             "line_primary_button_url", "line_secondary_button_text", "line_secondary_button_url",
                             "line_support_value", "line_support_text", "line_decoration_image"), singleton=True,
                            image="line_decoration_image"),
                     Source("genetica.GeneticLine", "Líneas marcadas como activas y destacadas",
                            ("name", "brand_name", "summary", "description", "application",
                             "main_image", "brand_logo", "order", "is_featured", "is_active"),
                            (("is_active", True), ("is_featured", True)), image="main_image",
                            note="IMPORTANTE: en la web se muestra solo la PRIMERA línea activa y destacada según orden/ID. Si hay varias, ordena cuál va primero.")),
            static_images=("crafto/gravior/genetics/genetics-decoration.webp",
                           "crafto/gravior/genetics/genetics-line-main.webp",
                           "crafto/gravior/genetics/genetics-line-support.webp"),
            note="El logo debe ser oficial y autorizado; imagen, descripción y marca se toman del registro destacado."),
        Section("05", "Características genéticas", "Tarjetas de la línea destacada",
            sources=(Source("genetica.GeneticsPage", "Título y descripción de GE-05",
                            ("features_section_title", "features_section_description"), singleton=True),
                     Source("genetica.GeneticLine", "Línea genética de referencia",
                            ("name", "secondary_image", "order", "is_featured", "is_active"),
                            (("is_active", True), ("is_featured", True)), image="secondary_image",
                            note="Solo la primera línea destacada activa suministra las tarjetas de la web."),
                     Source("genetica.GeneticFeature", "Tarjetas de características",
                            ("genetic_line", "title", "description", "image", "icon_image",
                             "link_url", "order", "is_active"), image="image",
                            note="En el sitio se muestran únicamente las tarjetas activas de la primera línea destacada. Verifica la línea asignada.")),
            static_images=("crafto/gravior/genetics/genetics-feature-default.webp",
                           "crafto/gravior/genetics/genetics-feature-icon-default.webp"),
            note="Cada tarjeta usa su propia imagen o, si no existe, el fondo secundario de la línea o un recurso static."),
        Section("06", "CTA final", "Mensaje breve y enlace de contacto",
            sources=(Source("genetica.GeneticsPage", "Mensaje final de Genética",
                            ("cta_badge", "cta_prefix", "cta_highlight", "cta_suffix", "cta_url"), singleton=True),),
            note="El destino del enlace debe ser real y estar validado."),
    )),
    Page("calidad", "Calidad y bioseguridad", "calidad:index", ready=False, models=("calidad.QualityPage", "calidad.QualityArea")),
    Page("productos", "Productos", "productos:index", ready=False, models=("productos.ProductCategory", "productos.Product")),
    Page("instalaciones", "Instalaciones", "infraestructura:index", ready=False, models=("infraestructura.FacilityCategory", "infraestructura.Facility")),
    Page("equipo", "Equipo", "equipo:index", ready=False, models=("equipo.TeamMember",)),
    Page("aliados", "Aliados", "aliados:index", ready=False, models=("aliados.Partner",)),
    Page("actualidad", "Actualidad", "actualidad:index", ready=False, models=("actualidad.Post",)),
    Page("contacto", "Contacto", "contacto:index", ready=False, models=("core.SiteConfiguration", "contacto.ContactReason")),
)



# GRAVIOR_LOTE_8_14_PANEL_EDICION
# Reemplaza exclusivamente las páginas marcadas como pendientes.
# Conserva Inicio, Nosotros, Genética y cualquier personalización ya terminada.
from apps.core.content_web_remaining import build_remaining_pages
_GRAVIOR_ADDITIONAL_PAGES = {p.slug: p for p in build_remaining_pages(Page, Section, Source)}
PAGES = tuple(_GRAVIOR_ADDITIONAL_PAGES.get(p.slug, p) if not p.ready else p for p in PAGES)


# GRAVIOR_INSTALACIONES_PANEL_V1
# Sustituye solamente Instalaciones; conserva el resto de páginas del panel.
from apps.infraestructura.content_panel import build_facility_page
PAGES = tuple(build_facility_page(Page, Section, Source) if p.slug == 'instalaciones' else p for p in PAGES)

# GRAVIOR_EQUIPO_PANEL_WEBP_V1
from apps.equipo.content_panel import build_team_page
_team_editor_page = build_team_page(Page, Section, Source)
PAGES = tuple(_team_editor_page if p.slug == 'equipo' else p for p in PAGES)
if not any(p.slug == 'equipo' for p in PAGES):
    PAGES = (*PAGES, _team_editor_page)

# GRAVIOR_ALIADOS_PANEL_WEBP_V1
from apps.aliados.content_panel import build_partner_page
_partner_editor_page = build_partner_page(Page, Section, Source)
PAGES = tuple(_partner_editor_page if p.slug == 'aliados' else p for p in PAGES)
if not any(p.slug == 'aliados' for p in PAGES):
    PAGES = (*PAGES, _partner_editor_page)

# GRAVIOR_ACTUALIDAD_PANEL_WEBP_V1
from apps.actualidad.content_panel import build_news_page
_news_editor_page = build_news_page(Page, Section, Source)
PAGES = tuple(_news_editor_page if p.slug == 'actualidad' else p for p in PAGES)
if not any(p.slug == 'actualidad' for p in PAGES):
    PAGES = (*PAGES, _news_editor_page)

# GRAVIOR_CONTACTO_PANEL_V1
from apps.contacto.content_panel import build_contact_page
_contact_editor_page = build_contact_page(Page, Section, Source)
PAGES = tuple(_contact_editor_page if p.slug == 'contacto' else p for p in PAGES)
if not any(p.slug == 'contacto' for p in PAGES):
    PAGES = (*PAGES, _contact_editor_page)

def _page_or_404(slug):
    for page in PAGES:
        if page.slug == slug:
            return page
    raise Http404("Página no reconocida")


def _section_or_404(page, number):
    for section in page.sections:
        if section.number == number:
            return section
    raise Http404("Sección no reconocida")


def _public_url(page, section=None):
    url = reverse(page.url_name)
    if section:
        if page.slug == "genetica":
            return f"{url}#gravior-genetica-{section.number}"
        # IDs de Inicio se añadieron en index sectorizado; no se inventan IDs de otras páginas.
        if page.slug == "inicio":
            return f"{url}#gravior-inicio-{section.number}"
        if page.slug in ('calidad', 'productos', 'instalaciones',
                             'equipo', 'aliados', 'actualidad', 'contacto'):
            return f"{url}#gravior-{page.slug}-{section.number}"
    if section and page.slug == 'contacto':
        return f'{url}#gravior-contacto-{section.number}'
    return url


def _model_admin_url(model, obj=None):
    opts = model._meta
    name = f"admin:{opts.app_label}_{opts.model_name}_"
    if obj:
        return reverse(name + "change", args=(quote(obj.pk),))
    return reverse(name + "changelist")


def _source_data(site, request, source):
    model = apps.get_model(source.model)
    registered = site._registry.get(model)
    if not registered or not registered.has_view_or_change_permission(request):
        return None
    qs = model._default_manager.all()
    if source.filter_by:
        qs = qs.filter(**dict(source.filter_by))
    queryset = list(qs[:25])
    instance = queryset[0] if source.singleton and queryset else None
    fields = [(field, str(model._meta.get_field(field).verbose_name)) for field in source.fields]
    # Miniaturas junto a CADA campo de fotografía, no solo la imagen principal.
    image_previews = []
    if instance:
        for field_name in source.fields:
            model_field = model._meta.get_field(field_name)
            if model_field.get_internal_type() == 'ImageField':
                image = getattr(instance, field_name, None)
                if image:
                    try:
                        image_previews.append({'field': field_name, 'url': image.url})
                    except (ValueError, AttributeError):
                        pass
    can_change = bool(instance and registered.has_change_permission(request, instance))
    can_add = registered.has_add_permission(request)
    cards = []
    for obj in queryset:
        image_url = ""
        if source.image:
            image = getattr(obj, source.image, None)
            if image:
                try:
                    image_url = image.url
                except (ValueError, AttributeError):
                    pass
        details = []
        for field_name, field_title in fields:
            value = getattr(obj, field_name, None)
            if field_name == source.image:
                continue
            if isinstance(value, bool):
                value = "Sí" if value else "No"
            elif value is None:
                value = ""
            elif isinstance(value, FieldFile):
                value = "Imagen cargada" if value.name else "Sin imagen"
            details.append((field_title, str(value)[:180]))
        cards.append({
            "title": str(obj), "details": details, "image_url": image_url,
            "edit_url": _model_admin_url(model, obj) if registered.has_change_permission(request, obj) else None,
        })
    add_url = None
    if can_add:
        add_url = reverse(f"admin:{model._meta.app_label}_{model._meta.model_name}_add")
        if source.model == "core.CallToAction" and source.filter_by:
            add_url += "?" + urlencode(dict(source.filter_by))
    return {
        "source": source, "fields": fields, "count": qs.count(), "cards": cards,
        "list_url": _model_admin_url(model), "add_url": add_url,
        "instance": instance, "model": model, "admin": registered, "can_change": can_change,
        "image_previews": image_previews,
    }


def index_view(site, request):
    return TemplateResponse(request, "admin/contenido_web/home.html", {
        **site.each_context(request), "title": "Contenido Web · GRAVIOR", "pages": PAGES,
    })


def page_view(site, request, slug):
    page = _page_or_404(slug)
    admin_fallbacks = []
    if not page.ready:
        for model_label in page.models:
            model = apps.get_model(model_label)
            admin_obj = site._registry.get(model)
            if admin_obj and admin_obj.has_view_or_change_permission(request):
                admin_fallbacks.append((model._meta.verbose_name_plural.capitalize(), _model_admin_url(model)))
    return TemplateResponse(request, "admin/contenido_web/page.html", {
        **site.each_context(request), "title": f"Contenido Web · {page.title}",
        "page": page, "web_url": _public_url(page), "fallbacks": admin_fallbacks,
    })


def section_view(site, request, slug, number):
    if slug == 'contacto':
        from apps.contacto.models import ContactPage
        ContactPage.get_current()
    if slug == 'actualidad':
        from apps.actualidad.models import NewsPage
        NewsPage.get_current()
    if slug == 'aliados':
        from apps.aliados.models import PartnerPage
        PartnerPage.get_current()
    if slug == 'equipo':
        from apps.equipo.models import TeamPage
        TeamPage.get_current()
    if slug == 'instalaciones':
        from apps.infraestructura.models import FacilityPage
        FacilityPage.get_current()
    page = _page_or_404(slug)
    if not page.ready:
        raise Http404("Panel pendiente de preparar")
    section = _section_or_404(page, number)
    sources = []
    for idx, source in enumerate(section.sources):
        source_data = _source_data(site, request, source)
        if source_data:
            source_data["idx"] = idx
            sources.append(source_data)

    # Se crea SOLO un ModelForm de la seccion cuyo singleton ya existe.
    # La validacion nativa del modelo se conserva y la edicion de registros multiples
    # sigue dentro del ModelAdmin existente (sin duplicar logica de guardado).
    bound_forms = []
    if request.method == "POST":
        selected = request.POST.get("source")
        if selected is None or not selected.isdecimal():
            raise Http404("Formulario inválido")
        target = next((s for s in sources if str(s["idx"]) == selected), None)
        if not target or not target["source"].singleton or not target["instance"] or not target["can_change"]:
            raise Http404("No autorizado para editar esta sección")
        form_type = modelform_factory(target["model"], fields=target["source"].fields)
        form = form_type(request.POST, request.FILES, instance=target["instance"])
        if form.is_valid():
            if form.has_changed():
                with transaction.atomic():
                    saved_object = form.save()
                    target["admin"].log_change(
                        request, saved_object, "Contenido Web: " + ", ".join(form.changed_data)
                    )
                messages.success(request, f"Se guardó: {target['source'].title}.")
            else:
                messages.info(request, "No había cambios para guardar.")
            return redirect(reverse("admin:gravior_cw_section", kwargs={"slug": slug, "number": number}))
        target["form"] = form

    for src in sources:
        if src["source"].singleton and src["instance"] and src["can_change"]:
            if "form" not in src:
                form_type = modelform_factory(src["model"], fields=src["source"].fields)
                src["form"] = form_type(instance=src["instance"])
            # No dividir labels, hints o widgets en listas de caracteres.
            bound_forms.append(src)

    assets = []
    for item in section.static_images:
        assets.append({"name": item.split("/")[-1], "path": item, "exists": bool(finders.find(item)), "url": static(item)})
    return TemplateResponse(request, "admin/contenido_web/section.html", {
        **site.each_context(request), "title": f"{page.title} · {section.number} · {section.title}",
        "page": page, "section": section, "sources": sources, "forms": bound_forms,
        "assets": assets, "web_url": _public_url(page, section),
        "page_url": reverse("admin:gravior_cw_page", kwargs={"slug": page.slug}),
    })
