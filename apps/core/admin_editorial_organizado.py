"""GRAVIOR · Guías por página, códigos de campos y miniaturas MEDIA/STATIC.

Presentación del administrador solamente: no modifica modelos, archivos, relaciones,
metadatos SEO ni los contenidos almacenados. Las rutas STATIC están basadas en los
HTML públicos y se muestran como ausentes si no hay archivo físico.
"""
import re
from collections import defaultdict
from django.contrib import admin
from django.contrib.staticfiles import finders
from django.db import models
from django.core.exceptions import FieldDoesNotExist
from django.templatetags.static import static
from django.urls import NoReverseMatch, reverse
from django.utils.html import format_html, format_html_join

# (código, título realmente visible en la plantilla, modelos que editan su contenido)
# Los bloques no administrables se identifican como HTML fijo, sin inventar modelos.
PAGINAS = {
    'inicio.HomePageContent': (
        ('IN-01', 'Portada · slider principal', ('inicio.HeroSlide',)),
        ('IN-02', 'Franja de mensajes', ('inicio.HomePageContent',)),
        ('IN-03', 'Sobre GRAVIOR', ('inicio.HomePageContent', 'empresa.AboutPage')),
        ('IN-04', 'Por qué GRAVIOR · diferenciales e indicadores', ('inicio.HomePageContent', 'inicio.Differential', 'inicio.Statistic')),
        ('IN-05', 'Soluciones y pestañas', ('inicio.HomePageContent', 'inicio.HomeSolutionTab', 'genetica.GeneticLine', 'productos.Product', 'calidad.QualityArea')),
        ('IN-06', 'Conocimiento aplicado', ('inicio.HomePageContent',)),
        ('IN-07', 'Proceso de trabajo y contacto comercial', ('inicio.HomePageContent', 'inicio.ProcessStep', 'core.CallToAction')),
        ('IN-08', 'Equipo técnico destacado', ('inicio.HomePageContent', 'equipo.TeamMember')),
        ('IN-09', 'Testimonios autorizados', ('inicio.HomePageContent', 'inicio.HomeTestimonial')),
    ),
    'empresa.AboutPage': (
        ('NO-01', 'Cabecera e introducción', ('empresa.AboutPage',)),
        ('NO-02', 'Nuestra visión · dos fotografías y propuesta', ('empresa.AboutPage',)),
        ('NO-03', 'Propósito institucional', ('empresa.AboutPage',)),
        ('NO-04', 'Lo que hacemos · valores corporativos', ('empresa.AboutPage', 'empresa.CorporateValue')),
        ('NO-05', 'Por qué GRAVIOR · diferenciales y contacto', ('empresa.AboutPage', 'inicio.Differential', 'core.CallToAction')),
        ('NO-06', 'Marcas del Grupo GRAVIOR', ('empresa.AboutPage', 'empresa.GroupBrand')),
    ),
    'genetica.GeneticsPage': (
        ('GE-01', 'Cabecera', ('genetica.GeneticsPage',)),
        ('GE-02', 'Introducción por línea genética', ('genetica.GeneticLine',)),
        ('GE-03', 'Pestañas, fichas y documentación técnica', ('genetica.GeneticTechnicalSection', 'genetica.GeneticTechnicalItem', 'genetica.GeneticDocument')),
        ('GE-05', 'Características por línea', ('genetica.GeneticLine', 'genetica.GeneticFeature')),
        ('GE-06', 'Llamado a la acción por línea', ('genetica.GeneticLine',)),
    ),
    'calidad.QualityPage': (
        ('CA-01', 'Portada', ('calidad.QualityPage',)),
        ('CA-02', 'Nuestro compromiso · presentación y respaldo', ('calidad.QualityPage',)),
        ('CA-03', 'Áreas de calidad y bioseguridad', ('calidad.QualityPage', 'calidad.QualityArea')),
    ),
    'productos.ProductCatalogSEO': (
        ('PR-01', 'Portada general y respaldo del producto destacado', ('productos.ProductCatalogSEO', 'productos.Product')),
        ('PR-02', 'Propuesta general y características del destacado', ('productos.ProductCatalogSEO', 'productos.ProductFeature')),
        ('PR-03', 'Categorías, tarjetas y etiquetas', ('productos.ProductCatalogSEO', 'productos.ProductCategory', 'productos.Product', 'productos.ProductFeature', 'productos.ProductDocument', 'genetica.GeneticLine')),
    ),
    'infraestructura.FacilityPage': (
        ('IN-01', 'Portada de instalaciones', ('infraestructura.FacilityPage',)),
        ('IN-02', 'Presentación y video', ('infraestructura.FacilityPage',)),
        ('IN-03', 'Franja de respaldo', ('infraestructura.FacilityPage',)),
        ('IN-04', 'Áreas de infraestructura · categorías', ('infraestructura.FacilityPage', 'infraestructura.FacilityCategory')),
        ('IN-05', 'Infraestructura con propósito', ('infraestructura.FacilityPage',)),
        ('IN-06', 'Banner de equipo', ('infraestructura.FacilityPage',)),
    ),
    'equipo.TeamPage': (
        ('EQ-01', 'Portada del equipo', ('equipo.TeamPage',)),
        ('EQ-02', 'Presentación del equipo', ('equipo.TeamPage',)),
        ('EQ-03', 'Integrantes y tarjeta de contacto', ('equipo.TeamPage', 'equipo.TeamMember')),
    ),
    'aliados.PartnerPage': (
        ('AL-01', 'Portada', ('aliados.PartnerPage',)),
        ('AL-02', 'Presentación y respaldo', ('aliados.PartnerPage',)),
        ('AL-03', 'Tarjetas de aliados estratégicos', ('aliados.PartnerPage', 'aliados.Partner')),
    ),
    'actualidad.NewsPage': (
        ('AC-01', 'Portada', ('actualidad.NewsPage',)),
        ('AC-02', 'Biblioteca documental · encabezado y documentos PDF', ('actualidad.NewsPage', 'actualidad.PDFDocument')),
        ('AC-03', 'Noticias, categorías y publicaciones', ('actualidad.NewsPage', 'actualidad.PostCategory', 'actualidad.Post')),
    ),
    'contacto.ContactPage': (
        ('CO-01', 'Portada', ('contacto.ContactPage',)),
        ('CO-02', 'Pestañas, números, mensajes e imágenes desde Configuración general', ('core.SiteConfiguration', 'core.CorporateEmail', 'contacto.ContactPage')),
        ('CO-03', 'Banner intermedio', ('contacto.ContactPage',)),
        ('CO-04', 'Formulario, motivos de consulta y envío de correo', ('contacto.ContactPage', 'contacto.ContactReason', 'core.SiteConfiguration')),
        ('CO-05', 'Mapa y ubicación', ('contacto.ContactPage', 'core.SiteConfiguration')),
    ),
    'core.SiteConfiguration': (
        ('CG-01', 'Identidad empresarial', ('core.SiteConfiguration',)),
        ('CG-02', 'Identidad visual', ('core.SiteConfiguration',)),
        ('CG-03', 'Contacto y WhatsApp general', ('core.SiteConfiguration',)),
        ('CG-WA-01', 'WhatsApp Ventas', ('core.SiteConfiguration',)),
        ('CG-WA-02', 'WhatsApp Administración', ('core.SiteConfiguration',)),
        ('CG-WA-03', 'WhatsApp Logística', ('core.SiteConfiguration',)),
        ('CG-WA-04', 'WhatsApp Distribución', ('core.SiteConfiguration',)),
        ('CG-04', 'Dirección y horarios', ('core.SiteConfiguration',)),
        ('CG-05', 'Información legal y SEO (sin cambios)', ('core.SiteConfiguration',)),
        ('CG-SMTP-01', 'Envíos de contacto · remitente y destinatarios', ('core.SiteConfiguration',)),
    ),
}

# Tabla explícita de respaldo real; los campos que NO lo tengan presentan
# «Sin respaldo STATIC», sin inventar rutas ni usar una imagen incorrecta.
RESPALDOS = {
    'inicio.HomePageContent': {
        'about_detail_image': 'crafto/gravior/home/pollo.webp',
        'why_support_image': 'crafto/gravior/home/respaldo-tecnico.png',
        'knowledge_main_image': 'crafto/images/gravior/home/field-main.jpg',
        'knowledge_video_image': 'crafto/images/gravior/home/field-video.jpg',
        'knowledge_icon_image': 'crafto/images/gravior/home/field-icon.jpg',
    },
    'empresa.AboutPage': {
        'main_image': 'crafto/gravior/about/about-main.webp',
        'secondary_image': 'crafto/gravior/about/about-secondary.webp',
        'purpose_graphic_image': 'crafto/gravior/about/about-purpose-graphic.webp',
        'purpose_decoration_image': 'gravior/graviorfavicon.png',
        'why_image': 'crafto/gravior/about/pollito.png',
    },
    'empresa.CorporateValue': {'image': 'crafto/gravior/home/pollo.webp'},
    'genetica.GeneticsPage': {
        'hero_image': 'crafto/gravior/genetics/genetics-hero.webp',
    },
    'genetica.GeneticLine': {
        'intro_image': 'crafto/gravior/genetics/genetics-intro-main.webp',
    },
    'genetica.GeneticTechnicalItem': {'image': 'crafto/gravior/genetics/genetics-item-default.webp'},
    'calidad.QualityPage': {
        'main_image': 'crafto/gravior/quality/placeholder-hero.webp',
        'decoration_image': 'crafto/gravior/quality/placeholder-decoration.png',
        'intro_image': 'crafto/gravior/genetics/bio2.png',
        'proof_image': 'crafto/gravior/genetics/bio.webp',
    },
    'calidad.QualityArea': {'image': 'crafto/gravior/quality/placeholder-card.webp'},
    'productos.ProductCatalogSEO': {'hero_image': 'gravior/products/placeholder-hero.webp'},
    'productos.Product': {
        'banner_image': 'gravior/products/placeholder-hero.webp',
        'main_image': 'gravior/products/placeholder-hero.webp',
        'card_side_image': 'gravior/products/placeholder-card-side.webp',
    },
    'infraestructura.FacilityPage': {
        'hero_image': 'gravior/facilities/hero.webp',
        'intro_image': 'gravior/facilities/intro-main.webp',
        'intro_decoration_image': 'gravior/facilities/intro-decoration.webp',
        'strip_decoration_image': 'gravior/facilities/strip-decoration.webp',
        'strip_icon_image': 'gravior/facilities/strip-icon.webp',
        'purpose_decoration_image': 'gravior/facilities/purpose-decoration.webp',
        'purpose_figure_image': 'gravior/facilities/purpose-figure.webp',
        'closing_decoration_image': 'gravior/facilities/closing-decoration.webp',
        'closing_banner_image': 'gravior/facilities/closing-banner.webp',
        'closing_icon_image': 'gravior/facilities/closing-icon.webp',
    },
    'infraestructura.FacilityCategory': {'main_image': 'gravior/facilities/card-default.webp'},
    'equipo.TeamPage': {
        'hero_image': 'gravior/team/hero-default.webp',
        'intro_decoration_image': 'gravior/team/decoration-default.webp',
        'intro_round_image': 'gravior/team/circle-default.webp',
        'section_decoration_image': 'gravior/team/section-default.webp',
    },
    'equipo.TeamMember': {'photo': 'gravior/team/profile-default.webp'},
    'aliados.PartnerPage': {
        'hero_image': 'gravior/partners/hero-default.webp',
        'decoration_image': 'gravior/partners/decoration-default.webp',
        'intro_image': 'gravior/partners/intro-default.webp',
        'proof_image': 'gravior/partners/proof-default.webp',
    },
    'actualidad.NewsPage': {'hero_image': 'gravior/news/hero-default.webp'},
    'actualidad.Post': {'main_image': 'gravior/news/card-default.webp'},
    'contacto.ContactPage': {
        'hero_image': 'gravior/contact/hero-default.webp',
        'section_background_image': 'gravior/contact/banner-default.webp',
        'form_decoration_image': 'gravior/contact/form-decoration-default.webp',
    },
    'core.SiteConfiguration': {
        'whatsapp_general_image': 'gravior/contact/contacto.webp',
        'whatsapp_sales_image': 'gravior/contact/contacto.webp',
        'whatsapp_administration_image': 'gravior/contact/contacto.webp',
        'whatsapp_logistics_image': 'gravior/contact/contacto.webp',
        'whatsapp_distribution_image': 'gravior/contact/contacto.webp',
    },
}

# Etiquetas de sección para modelos sin formsets propios o cuyo campo se usa
# en un bloque distinto del que tradicionalmente decía su administrador.
SECCION_POR_MODELO = {
    'inicio.HeroSlide':'IN-01', 'inicio.Differential':'IN-04',
    'inicio.Statistic':'IN-04', 'inicio.ProcessStep':'IN-07',
    'inicio.HomeSolutionTab':'IN-05', 'inicio.HomeTestimonial':'IN-09',
    'empresa.CorporateValue':'NO-04', 'empresa.GroupBrand':'NO-06',
    'genetica.GeneticLine':'GE-02', 'genetica.GeneticFeature':'GE-05',
    'genetica.GeneticDocument':'GE-03', 'genetica.GeneticTechnicalSection':'GE-03',
    'genetica.GeneticTechnicalItem':'GE-03',
    'calidad.QualityArea':'CA-03', 'calidad.QualityStep':'CA-03',
    'productos.ProductCategory':'PR-03', 'productos.Product':'PR-03',
    'productos.ProductFeature':'PR-03', 'productos.ProductDocument':'PR-03',
    'infraestructura.FacilityCategory':'IN-04',
    'equipo.TeamMember':'EQ-03', 'aliados.Partner':'AL-03',
    'actualidad.PostCategory':'AC-03', 'actualidad.Post':'AC-03',
    'actualidad.PDFDocument':'AC-02',
    'contacto.ContactReason':'CO-04',
    'core.CorporateEmail':'CG-03', 'core.SocialNetwork':'CG-02',
    'core.CallToAction':'CG-03',
}

# Esta relación se usa como guía; no crea un modelo nuevo ni un sistema paralelo.
PREFIJO_HTML = {
    'inicio.HomePageContent':'gravior-inicio-',
    'empresa.AboutPage':'gravior-nosotros-',
    'genetica.GeneticsPage':'gravior-genetica-',
    'calidad.QualityPage':'gravior-calidad-',
    'productos.ProductCatalogSEO':'gravior-productos-',
    'infraestructura.FacilityPage':'gravior-instalaciones-',
    'equipo.TeamPage':'gravior-equipo-',
    'aliados.PartnerPage':'gravior-aliados-',
    'actualidad.NewsPage':'gravior-actualidad-',
    'contacto.ContactPage':'gravior-contacto-',
}


def _link_model(ref, current):
    if ref == current:
        return format_html('<span>Esta ficha</span>')
    try:
        app, model = ref.split('.')
        url = reverse(f'admin:{app}_{model.lower()}_changelist')
    except (ValueError, NoReverseMatch):
        return format_html('<span>{}</span>', ref)
    return format_html('<a href="{}">{}</a>', url, ref.split('.')[-1])


def guia_pagina(modelo):
    rows = []
    for code, title, refs in PAGINAS[modelo]:
        links = format_html_join(' · ', '{}', ((_link_model(ref, modelo),) for ref in refs))
        rows.append((code, title, links))
    cuerpo = format_html_join('',
        '<tr><td style="padding:7px 9px;border-bottom:1px solid #ddd;font-weight:700;white-space:nowrap;">{}</td>'
        '<td style="padding:7px 9px;border-bottom:1px solid #ddd;">{}</td>'
        '<td style="padding:7px 9px;border-bottom:1px solid #ddd;">{}</td></tr>', rows)
    return format_html(
        '<div class="gravior-admin-section-map" style="width:100%;max-width:none;overflow-x:auto;">'
        '<table style="width:100%;border-collapse:collapse;font-size:12px;line-height:1.5">'
        '<thead><tr style="background:var(--darkened-bg,#eee);">'
        '<th style="text-align:left;padding:7px 9px;">Código HTML</th>'
        '<th style="text-align:left;padding:7px 9px;">Sección real</th>'
        '<th style="text-align:left;padding:7px 9px;">Modelo de edición</th></tr></thead>'
        '<tbody>{}</tbody></table></div>', cuerpo)


def _tile(etiqueta, url, ruta, nota, ajuste):
    if url:
        dibujo = format_html(
            '<a href="{}" target="_blank" rel="noopener noreferrer" '
            'style="display:block;width:100%;height:100%;">'
            '<img src="{}" alt="{}" loading="lazy" '
            'style="display:block;width:100%;height:100%;object-fit:{};"></a>',
            url, url, etiqueta, ajuste)
    else:
        dibujo = format_html('<span style="font-size:11px;color:#777;padding:6px;">{}</span>', nota)
    return format_html(
        '<div style="width:160px;min-width:160px;max-width:160px;flex:0 0 160px;white-space:normal;">'
        '<div style="font-size:11px;font-weight:600;margin-bottom:4px;">{}</div>'
        '<div style="width:158px;height:95px;border:1px solid #ddd;border-radius:5px;'
        'display:flex;align-items:center;justify-content:center;overflow:hidden;background:var(--darkened-bg,#f6f6f6);">{}</div>'
        '<div style="font-size:10px;color:var(--body-quiet-color,#777);overflow-wrap:anywhere;margin-top:4px;">{}</div>'
        '</div>', etiqueta, dibujo, ruta)


def comparar_imagen(archivo, ruta_static, campo=''):
    media_url = ''
    if archivo:
        try:
            media_url = archivo.url
        except (ValueError, AttributeError, OSError):
            pass
    ruta_media = getattr(archivo, 'name', '') if media_url else 'Sin archivo MEDIA'
    static_url = ''
    if ruta_static:
        try:
            if finders.find(ruta_static):
                static_url = static(ruta_static)
        except (OSError, ValueError, KeyError):
            pass
    ajuste = 'contain' if any(x in campo for x in ('icon', 'logo', 'decoration', 'favicon', 'isotype')) else 'cover'
    return format_html(
        '<div style="display:flex;flex-direction:row;flex-wrap:nowrap;align-items:flex-start;'
        'gap:12px;max-width:100%;overflow-x:auto;">{}{}</div>',
        _tile('MEDIA · Imagen cargada', media_url, ruta_media, 'Sin imagen cargada', ajuste),
        _tile('STATIC · Respaldo', static_url, ruta_static or 'Este campo no usa STATIC',
              'Sin respaldo STATIC' if not ruta_static else 'Archivo STATIC no encontrado', ajuste),
    )


def _es_preview_anterior(nombre):
    if not isinstance(nombre, str):
        return False
    # No eliminar vistas derivadas que dependen de otros modelos, documentos o enlaces.
    if nombre in ('logo_genetico_preview', 'pdf_link'):
        return False
    return nombre.endswith('_preview') or nombre.startswith('preview_') or nombre in (
        'hero_comparacion', 'imagen_comparacion', 'imagen_subida_preview',
    )


class SeccionesAdminMixin:
    """Aplica a ModelAdmin nativos, sin duplicar registros ni crear panel externo."""
    _gravior_code_pattern = re.compile(r'\b(?:CG-SMTP-\d{2}|CG-WA-\d{2}|CG-\d{2}|IN-\d{2}|NO-\d{2}|GE-\d{2}|CA-\d{2}|PR-\d{2}|EQ-\d{2}|AL-\d{2}|AC-\d{2}|CO-\d{2})\b')

    def _gravior_modelo(self):
        return self.model._meta.label

    def _gravior_image_callables(self):
        if not hasattr(self, '_gravior_readonly_images'):
            modelo = self._gravior_modelo()
            result = {}
            for f in self.model._meta.fields:
                if not isinstance(f, models.ImageField):
                    continue
                nombre = f.name
                if modelo == 'actualidad.Post' and nombre == 'main_image':
                    continue  # El editor muestra los dos encuadres y sus respaldos.
                if nombre == 'seo_image':
                    continue  # SEO muestra origen MEDIA/STATIC y resultado social en su propia caja.
                fallback = RESPALDOS.get(modelo, {}).get(nombre, '')

                def mostrar(obj, _nombre=nombre, _fallback=fallback, _modelo=modelo):
                    return comparar_imagen(getattr(obj, _nombre, None) if obj else None,
                                           _fallback, campo='logo' if _modelo == 'empresa.GroupBrand' and _nombre == 'image' else _nombre)
                mostrar.__name__ = f'comparar_{nombre}_gravior'
                mostrar.short_description = f'Miniaturas MEDIA / STATIC [{self.model.__name__}.{nombre}]'
                result[nombre] = mostrar
            self._gravior_readonly_images = result
        return self._gravior_readonly_images

    @admin.display(description='GUÍA · Secciones HTML y modelos de edición')
    def mapa_secciones(self, obj):
        modelo = self._gravior_modelo()
        return guia_pagina(modelo) if modelo in PAGINAS else 'Sin guía de página'

    def get_readonly_fields(self, request, obj=None):
        anteriores = super().get_readonly_fields(request, obj)
        nuevos = tuple(self._gravior_image_callables().values())
        return tuple(anteriores) + tuple(f for f in nuevos if f not in anteriores) + (
            ('mapa_secciones',) if self._gravior_modelo() in PAGINAS and 'mapa_secciones' not in anteriores else ()
        )

    def get_fieldsets(self, request, obj=None):
        secciones = super().get_fieldsets(request, obj)
        campos_imagen = self._gravior_image_callables()
        salida = []
        es_pagina = self._gravior_modelo() in PAGINAS
        tiene_guia = False
        for titulo, opciones in secciones:
            opciones = dict(opciones)
            if 'mapa_secciones' in str(opciones.get('fields', ())):
                tiene_guia = True
            nuevos = []
            for fila in opciones.get('fields', ()):
                # Para pares o grupos conservar las columnas del formulario nativo.
                grupo = tuple(fila) if isinstance(fila, (tuple, list)) else (fila,)
                limpio = [field for field in grupo if not _es_preview_anterior(field)]
                if limpio:
                    nuevos.append(tuple(limpio) if isinstance(fila, (tuple, list)) and len(limpio)>1 else limpio[0])
                for name in limpio:
                    if isinstance(name, str) and name in campos_imagen:
                        nuevos.append(campos_imagen[name])
            opciones['fields'] = tuple(nuevos)
            salida.append((titulo, opciones))
        if es_pagina and not tiene_guia:
            salida.insert(0, ('GUÍA · Mapa de las secciones del HTML', {
                'fields': ('mapa_secciones',),
                'description': 'Secciones reales, códigos del HTML y enlaces a sus administradores originales.',
            }))
        return tuple(salida)

    def get_form(self, request, obj=None, change=False, **kwargs):
        formulario = super().get_form(request, obj, change=change, **kwargs)
        # No recorrer get_fieldsets cuando el ModelAdmin utiliza campos calculados
        # automáticamente: Django llama a get_form para obtener esos mismos campos.
        if not self.fieldsets:
            codigo = SECCION_POR_MODELO.get(self._gravior_modelo(), '')
            if codigo:
                for n, (name, campo) in enumerate(formulario.base_fields.items(), 1):
                    if name.lower() not in ('seo_title', 'seo_description'):
                        campo.label = f'{codigo}.{n:02d} · {campo.label} [{self.model.__name__}.{name}]'
            return formulario
        indices = defaultdict(int)
        prefijo = SECCION_POR_MODELO.get(self._gravior_modelo(), '')
        for titulo, opciones in self.get_fieldsets(request, obj):
            codigo = self._gravior_code_pattern.search(str(titulo))
            codigo = codigo.group(0) if codigo else prefijo
            if not codigo or ('SEO' in str(titulo).upper()) or str(titulo).lower() == 'registro':
                continue
            for grupo in opciones.get('fields', ()):
                for name in (grupo if isinstance(grupo, (tuple, list)) else (grupo,)):
                    if not isinstance(name, str) or name not in formulario.base_fields:
                        continue
                    campo = formulario.base_fields[name]
                    try:
                        self.model._meta.get_field(name)
                    except FieldDoesNotExist:
                        continue  # Campo virtual del formulario (no tocar).
                    indices[codigo] += 1
                    if not re.match(r'^[A-Z]{2}-(?:WA-)?\d{2}[.-]', str(campo.label)) and f'[{self.model.__name__}.{name}]' not in str(campo.label):
                        campo.label = f'{codigo}.{indices[codigo]:02d} · {campo.label} [{self.model.__name__}.{name}]'
        return formulario
