from django import forms
from django.contrib import admin
from django.contrib.staticfiles import finders
from django.templatetags.static import static
from django.utils.html import format_html
from apps.core.admin_utils import SingletonAdminMixin
from .models import (
    GeneticDocument, GeneticFeature, GeneticLine, GeneticsPage,
    GeneticTechnicalItem, GeneticTechnicalSection,
)

# GRAVIOR | Imágenes predeterminadas de Crafto
DEFAULT_HERO = 'crafto/gravior/genetics/genetics-hero.webp'
DEFAULT_INTRO_ICON = 'crafto/gravior/genetics/genetics-intro-icon.webp'
DEFAULT_INTRO_IMAGE = 'crafto/gravior/genetics/genetics-intro-main.webp'
DEFAULT_MAIN_IMAGE = 'crafto/gravior/genetics/genetics-line-main.webp'
DEFAULT_FEATURE = 'crafto/gravior/genetics/genetics-feature-default.webp'
DEFAULT_ITEM = 'crafto/gravior/genetics/genetics-item-default.webp'

# Identificadores de campos: sección, tipo y número.
# LEG = campo heredado; GL = dato general de la línea genética.
CODIGOS = {
    'GeneticsPage': {
        'page_title': ('GE-01-TXT-01', 'Título de la cabecera'),
        'headline': ('GE-01-TXT-02', 'Mensaje principal de la cabecera'),
        'hero_image': ('GE-01-IMG-01', 'Fotografía de cabecera'),
        'intro_text': ('LEG-GE02-01', 'Texto anterior, respaldo de COBB500'),
        'intro_highlight': ('LEG-GE02-02', 'Destacado anterior, respaldo de COBB500'),
        'features_section_title': ('LEG-GE05-01', 'Título anterior, respaldo de COBB500'),
        'features_section_description': ('LEG-GE05-02', 'Descripción anterior, respaldo de COBB500'),
        'cta_badge': ('LEG-GE06-01', 'Etiqueta anterior del CTA'),
        'cta_prefix': ('LEG-GE06-02', 'Inicio anterior del CTA'),
        'cta_highlight': ('LEG-GE06-03', 'Texto anterior del enlace CTA'),
        'cta_suffix': ('LEG-GE06-04', 'Final anterior del CTA'),
        'cta_url': ('LEG-GE06-05', 'Enlace anterior del CTA'),
        'seo_title': ('SEO-01', 'Título SEO de la página'),
        'seo_description': ('SEO-02', 'Descripción SEO de la página'),
    },
    'GeneticLine': {
        'name': ('GL-01', 'Nombre de la línea genética'),
        'slug': ('GL-02', 'Identificador de la URL'),
        'brand_name': ('GL-03', 'Nombre de la marca genética'),
        'summary': ('GE-02-TXT-01', 'Resumen mostrado encima de GE-02'),
        'description': ('GL-04', 'Descripción amplia almacenada de esta línea'),
        'application': ('GL-05', 'Texto de aplicación o respaldo'),
        'brand_logo': ('GE-05-LOGO-01', 'Logotipo usado en las tarjetas GE-05'),
        'main_image': ('GL-IMG-01', 'Imagen general; diferente de la foto GE-02'),
        'intro_icon': ('GE-02-IMG-01', 'Icono de introducción de la línea'),
        'intro_text': ('GE-02-TXT-02', 'Texto de introducción'),
        'intro_highlight': ('GE-02-TXT-03', 'Texto destacado de introducción'),
        'intro_image': ('GE-02-IMG-02', 'Fotografía central de introducción'),
        'counter_documents_label': ('GE-02-IND-01', 'Nombre del contador de documentos'),
        'counter_sections_label': ('GE-02-IND-02', 'Nombre del contador de pestañas'),
        'features_section_title': ('GE-05-TXT-01', 'Título del conjunto de tarjetas'),
        'features_section_description': ('GE-05-TXT-02', 'Descripción del conjunto de tarjetas'),
        'secondary_image': ('GE-05-IMG-01', 'Fondo alternativo de tarjetas'),
        'cta_badge': ('GE-06-TXT-01', 'Etiqueta del llamado a la acción'),
        'cta_prefix': ('GE-06-TXT-02', 'Texto antes del enlace'),
        'cta_highlight': ('GE-06-TXT-03', 'Texto que tiene el enlace'),
        'cta_suffix': ('GE-06-TXT-04', 'Texto posterior al enlace'),
        'cta_url': ('GE-06-URL-01', 'Destino del enlace CTA'),
        'is_featured': ('PUB-01', 'Destacar en Inicio'),
        'order': ('PUB-02', 'Orden de las líneas'),
        'is_active': ('PUB-03', 'Mostrar u ocultar la línea'),
        'seo_title': ('SEO-01', 'Título SEO de la línea'),
        'seo_description': ('SEO-02', 'Descripción SEO de la línea'),
    },
    'GeneticFeature': {
        'genetic_line': ('GE-05-REF-01', 'Línea genética a la que pertenece'),
        'title': ('GE-05-TAR-01', 'Título de la tarjeta'),
        'description': ('GE-05-TAR-02', 'Descripción de la tarjeta'),
        'image': ('GE-05-IMG-02', 'Fotografía vertical de fondo de esta característica'),
        'link_url': ('GE-05-URL-01', 'Destino del enlace de la tarjeta'),
        'order': ('GE-05-PUB-01', 'Orden de la tarjeta'),
        'is_active': ('GE-05-PUB-02', 'Publicación de la tarjeta'),
    },
    'GeneticDocument': {
        'genetic_line': ('GE-03-DOC-01', 'Línea genética del documento'),
        'title': ('GE-03-DOC-02', 'Nombre del documento'),
        'document_type': ('GE-03-DOC-03', 'Clasificación del documento'),
        'file': ('GE-03-DOC-04', 'Archivo PDF del documento'),
        'order': ('GE-03-DOC-05', 'Orden del documento'),
        'is_active': ('GE-03-DOC-06', 'Publicación del documento'),
    },
    'GeneticTechnicalSection': {
        'title': ('GE-03-TAB-01', 'Nombre de la pestaña'),
        'slug': ('GE-03-TAB-02', 'Identificador de pestaña'),
        'genetic_line': ('GE-03-TAB-03', 'Línea genética de la pestaña'),
        'order': ('GE-03-TAB-04', 'Orden de pestañas'),
        'is_active': ('GE-03-TAB-05', 'Publicación de pestaña'),
    },
    'GeneticTechnicalItem': {
        'section': ('GE-03-FIC-01', 'Pestaña a la que pertenece'),
        'label': ('GE-03-FIC-02', 'Etiqueta lateral de ficha'),
        'title': ('GE-03-FIC-03', 'Título de ficha'),
        'badge_text': ('GE-03-FIC-04', 'Insignia de ficha'),
        'source_name': ('GE-03-FIC-05', 'Fuente de la información'),
        'source_role': ('GE-03-FIC-06', 'Tipo de información'),
        'image': ('GE-03-IMG-01', 'Imagen de ficha técnica'),
        'description': ('GE-03-FIC-07', 'Descripción técnica'),
        'document': ('GE-03-FIC-08', 'PDF vinculado'),
        'order': ('GE-03-FIC-09', 'Orden de ficha'),
        'is_active': ('GE-03-FIC-10', 'Publicación de ficha'),
    },
}


# GRAVIOR | Etiqueta breve: codigo · nombre [Modelo.campo]
class CamposCodificadosMixin:
    def formfield_for_dbfield(self, db_field, request, **kwargs):
        campo = super().formfield_for_dbfield(db_field, request, **kwargs)
        if campo is None:
            return None
        modelo = db_field.model.__name__
        nombre = db_field.name
        dato = CODIGOS.get(modelo, {}).get(nombre)
        etiqueta = str(campo.label or db_field.verbose_name)
        if modelo == 'GeneticLine' and nombre == 'name':
            etiqueta = 'Nombre comercial'
        else:
            etiqueta = etiqueta[:1].upper() + etiqueta[1:]
        prefijo = f'{dato[0]} · ' if dato else ''
        campo.label = f'{prefijo}{etiqueta} [{modelo}.{nombre}]'
        campo.help_text = ''
        # Campos de texto: siempre una fila completa y altura moderada.
        widget = campo.widget
        if isinstance(widget, forms.Textarea):
            if nombre in ('seo_description', 'summary'):
                filas = 2
            elif nombre == 'description' and modelo in ('GeneticLine', 'GeneticTechnicalItem'):
                filas = 4
            else:
                filas = 3
            widget.attrs['rows'] = filas
            widget.attrs['cols'] = 70
            widget.attrs['style'] = (
                widget.attrs.get('style', '').rstrip(';') +
                ';width:100%;max-width:100%;min-width:0;box-sizing:border-box;'
                'min-height:0;max-height:280px;resize:vertical;'
            )
        elif isinstance(widget, (forms.TextInput, forms.URLInput, forms.EmailInput)):
            widget.attrs['style'] = (
                widget.attrs.get('style', '').rstrip(';') +
                ';width:100%;max-width:100%;min-width:0;box-sizing:border-box;'
            )
        return campo

# GRAVIOR | Miniatura de listados
def miniatura(image, alto=45):
    if not image or not getattr(image, 'name', ''):
        return 'Sin subir'
    try:
        url = image.url
    except (ValueError, AttributeError, OSError, NotImplementedError):
        return 'URL no disponible'
    return format_html(
        '<a href="{}" target="_blank" rel="noopener noreferrer" title="{}">'
        '<img src="{}" style="height:{}px;max-width:90px;object-fit:contain;'
        'border:1px solid #ccc;border-radius:4px;background:#fff"></a>',
        url, image.name, url, alto
    )

# GE-05 | Miniatura MEDIA compacta, sin respaldo
# Las rutas largas se parten para no desbordar otros apartados del administrador.
def vista_imagen_caracteristica(image, alto=100):
    if not image or not getattr(image, 'name', ''):
        return 'Sin imagen subida'
    try:
        url = image.url
    except (ValueError, AttributeError, OSError, NotImplementedError):
        return 'Imagen no disponible'
    alto = min(int(alto), 110)
    return format_html(
        '<div style="display:block;box-sizing:border-box;max-width:100%;min-width:0;'
        'overflow:hidden;white-space:normal">'
        '<a href="{}" target="_blank" rel="noopener noreferrer">'
        '<img src="{}" style="display:block;width:auto;max-width:100%;max-height:{}px;'
        'height:auto;object-fit:contain;border:1px solid #ddd;border-radius:5px"></a>'
        '<code style="display:block;margin-top:4px;font-size:11px;white-space:normal;'
        'overflow-wrap:anywhere;word-break:break-word">{}</code></div>',
        url, url, alto, image.name
    )

# GRAVIOR | MEDIA y STATIC en una sola fila, sin desbordar el siguiente apartado
def comparar(image, defecto, codigo, alto=100):
    alto = min(int(alto), 100)
    subida = vista_imagen_caracteristica(image, alto)
    url_estatica = static(defecto)
    if finders.find(defecto):
        predeterminada = format_html(
            '<a href="{}" target="_blank" rel="noopener noreferrer">'
            '<img src="{}" style="display:block;width:auto;max-width:100%;'
            'max-height:{}px;height:auto;object-fit:contain;border:1px solid #ddd;'
            'border-radius:5px"></a>',
            url_estatica, url_estatica, alto
        )
    else:
        predeterminada = 'Archivo STATIC no encontrado'
    return format_html(
        '<div style="display:flow-root;clear:both;width:100%;max-width:520px;'
        'min-width:0;box-sizing:border-box;overflow:hidden;white-space:normal">'
        '<div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));'
        'gap:8px;width:100%;max-width:100%;box-sizing:border-box">'
        '<div style="min-width:0;max-width:100%;box-sizing:border-box;'
        'overflow:hidden;padding:8px;border:1px solid #ddd;border-radius:6px;'
        'white-space:normal;overflow-wrap:anywhere;word-break:break-word">'
        '<strong style="display:block;margin-bottom:6px">MEDIA</strong>{}</div>'
        '<div style="min-width:0;max-width:100%;box-sizing:border-box;'
        'overflow:hidden;padding:8px;border:1px solid #ddd;border-radius:6px;'
        'white-space:normal;overflow-wrap:anywhere;word-break:break-word">'
        '<strong style="display:block;margin-bottom:6px">STATIC</strong>{}'
        '<code style="display:block;margin-top:5px;font-size:11px;white-space:normal;'
        'overflow-wrap:anywhere;word-break:break-word">static/{}</code>'
        '</div></div></div>',
        subida, predeterminada, defecto
    )

# GE-01 | Página general de Genética
@admin.register(GeneticsPage)
class GeneticsPageAdmin(CamposCodificadosMixin, SingletonAdminMixin, admin.ModelAdmin):
    readonly_fields = ('hero_comparacion', 'created_at', 'updated_at')
    fieldsets = (
        ('GE-01 · Cabecera', {
            'fields': ('page_title', 'headline', 'hero_image', 'hero_comparacion')
        }),
        ('LEG · Textos anteriores de COBB500', {
            'classes': ('collapse',),
            'fields': (
                'intro_text', 'intro_highlight', 'features_section_title',
                'features_section_description', 'cta_badge', 'cta_prefix',
                'cta_highlight', 'cta_suffix', 'cta_url',
            )
        }),
        ('SEO', {
            'classes': ('collapse',),
            'fields': ('seo_title', 'seo_description')
        }),
        ('Registro', {
            'classes': ('collapse',),
            'fields': ('created_at', 'updated_at')
        }),
    )

    @admin.display(description='GE-01-IMG-01 · Miniaturas [GeneticsPage.hero_image]')
    def hero_comparacion(self, obj):
        return comparar(
            obj.hero_image if obj else None,
            DEFAULT_HERO, 'GE-01-IMG-01', 150
        )

# GE-05 | Características: fotografía propia, sin icono individual
class GeneticFeatureInline(CamposCodificadosMixin, admin.StackedInline):
    model = GeneticFeature
    extra = 0
    show_change_link = True
    readonly_fields = ('imagen_subida_preview',)
    fields = (
        'title', 'description', 'image', 'imagen_subida_preview',
        'link_url', ('order', 'is_active'),
    )

    @admin.display(description='GE-05-IMG-02 · Imagen subida [GeneticFeature.image]')
    def imagen_subida_preview(self, obj):
        return vista_imagen_caracteristica(obj.image if obj else None, 120)

# GE-03 | Documentos técnicos: formulario vertical sin tabla desbordada
class GeneticDocumentInline(CamposCodificadosMixin, admin.StackedInline):
    model = GeneticDocument
    extra = 0
    show_change_link = True
    fields = ('title', 'document_type', 'file', 'order', 'is_active')

# GE-02 / GE-05 / GE-06 | Líneas genéticas
@admin.register(GeneticLine)
class GeneticLineAdmin(CamposCodificadosMixin, admin.ModelAdmin):
    list_display = (
        'name', 'logo_lista', 'principal_lista', 'icono_lista',
        'intro_lista', 'fondo_lista', 'brand_name',
        'is_featured', 'order', 'is_active',
    )
    list_display_links = ('name',)
    list_editable = ('is_featured', 'order', 'is_active')
    list_filter = ('is_active', 'is_featured', 'brand_name')
    search_fields = ('name', 'brand_name', 'summary', 'description')
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = (
        'logo_comparacion', 'principal_comparacion',
        'icono_comparacion', 'intro_comparacion',
        'fondo_comparacion', 'created_at', 'updated_at',
    )
    inlines = (GeneticFeatureInline, GeneticDocumentInline)
    fieldsets = (
        ('GL · Datos generales', {'fields': (
            'name', 'slug', 'brand_name',
            'summary', 'description', 'application',
        )}),
        ('GE-05-LOGO-01 · Logotipo de marca', {
            'fields': ('brand_logo', 'logo_comparacion')
        }),
        ('GL-IMG-01 · Imagen principal general', {
            'fields': ('main_image', 'principal_comparacion')
        }),
        ('GE-02 · Introducción e indicadores', {'fields': (
            'intro_icon', 'icono_comparacion',
            'intro_text', 'intro_highlight',
            'intro_image', 'intro_comparacion',
            'counter_documents_label', 'counter_sections_label',
        )}),
        ('GE-05 · Características por línea', {'fields': (
            'features_section_title', 'features_section_description',
            'secondary_image', 'fondo_comparacion',
        )}),
        ('GE-06 · Llamado a la acción', {'fields': (
            'cta_badge', 'cta_prefix', 'cta_highlight',
            'cta_suffix', 'cta_url',
        )}),
        ('Publicación', {'fields': ('is_featured', 'order', 'is_active')}),
        ('SEO', {'classes': ('collapse',), 'fields': (
            'seo_title', 'seo_description',
        )}),
        ('Registro', {'classes': ('collapse',), 'fields': (
            'created_at', 'updated_at',
        )}),
    )

    @admin.display(description='GE-05 · Marca')
    def logo_lista(self, obj):
        return miniatura(obj.brand_logo)

    @admin.display(description='GL · Principal')
    def principal_lista(self, obj):
        return miniatura(obj.main_image)

    @admin.display(description='GE-02 · Icono')
    def icono_lista(self, obj):
        return miniatura(obj.intro_icon, 36)

    @admin.display(description='GE-02 · Imagen')
    def intro_lista(self, obj):
        return miniatura(obj.intro_image)

    @admin.display(description='GE-05 · Fondo')
    def fondo_lista(self, obj):
        return miniatura(obj.secondary_image)

    @admin.display(description='GE-05-LOGO-01 · Logotipo cargado [GeneticLine.brand_logo]')
    def logo_comparacion(self, obj):
        if not obj or not obj.brand_logo:
            return 'Sin logotipo cargado'
        return vista_imagen_caracteristica(obj.brand_logo, 110)

    @admin.display(description='GL-IMG-01 · Miniaturas')
    def principal_comparacion(self, obj):
        return comparar(
            obj.main_image if obj else None,
            DEFAULT_MAIN_IMAGE, 'GL-IMG-01'
        )

    @admin.display(description='GE-02-IMG-01 · Miniaturas')
    def icono_comparacion(self, obj):
        return comparar(
            obj.intro_icon if obj else None,
            DEFAULT_INTRO_ICON, 'GE-02-IMG-01'
        )

    @admin.display(description='GE-02-IMG-02 · Miniaturas')
    def intro_comparacion(self, obj):
        return comparar(
            obj.intro_image if obj else None,
            DEFAULT_INTRO_IMAGE, 'GE-02-IMG-02', 145
        )

    @admin.display(description='GE-05-IMG-01 · Miniaturas')
    def fondo_comparacion(self, obj):
        return comparar(
            obj.secondary_image if obj else None,
            DEFAULT_FEATURE, 'GE-05-IMG-01', 145
        )

# GE-05 | Características genéticas: imagen en listado y formulario
@admin.register(GeneticFeature)
class GeneticFeatureAdmin(CamposCodificadosMixin, admin.ModelAdmin):
    list_display = ('imagen_lista', 'title', 'genetic_line', 'order', 'is_active')
    list_display_links = ('imagen_lista', 'title')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active', 'genetic_line')
    search_fields = ('title', 'description')
    list_select_related = ('genetic_line',)
    readonly_fields = ('imagen_subida_preview', 'created_at', 'updated_at')
    fieldsets = (
        ('GE-05 · Característica genética', {
            'fields': ('genetic_line', 'title', 'description'),
        }),
        ('GE-05-IMG-02 · Fotografía de fondo', {
            'fields': ('image', 'imagen_subida_preview'),
        }),
        ('GE-05 · Enlace', {'fields': ('link_url',)}),
        ('Publicación', {'fields': ('order', 'is_active')}),
        ('Registro', {
            'classes': ('collapse',),
            'fields': ('created_at', 'updated_at'),
        }),
    )

    @admin.display(description='GE-05-IMG-02 · Foto [GeneticFeature.image]')
    def imagen_lista(self, obj):
        return miniatura(obj.image, 65)

    @admin.display(description='GE-05-IMG-02 · Imagen subida [GeneticFeature.image]')
    def imagen_subida_preview(self, obj):
        return vista_imagen_caracteristica(obj.image if obj else None, 170)

# GE-03 | Documentos técnicos
@admin.register(GeneticDocument)
class GeneticDocumentAdmin(CamposCodificadosMixin, admin.ModelAdmin):
    list_display = (
        'title', 'genetic_line', 'document_type',
        'file', 'order', 'is_active',
    )
    list_editable = ('order', 'is_active')
    list_filter = ('is_active', 'document_type', 'genetic_line')
    search_fields = ('title',)
    list_select_related = ('genetic_line',)

# GE-03 | Fichas dentro de pestañas
class GeneticTechnicalItemInline(CamposCodificadosMixin, admin.StackedInline):
    model = GeneticTechnicalItem
    extra = 0
    readonly_fields = ('imagen_comparacion',)
    fields = (
        'label', 'title', 'badge_text', 'source_name', 'source_role',
        'description', 'image', 'imagen_comparacion',
        'document', ('order', 'is_active'),
    )
    show_change_link = True

    @admin.display(description='GE-03-IMG-01 · Miniaturas [GeneticTechnicalItem.image]')
    def imagen_comparacion(self, obj):
        return comparar(
            obj.image if obj else None,
            DEFAULT_ITEM, 'GE-03-IMG-01'
        )

# GE-03 | Pestañas técnicas
@admin.register(GeneticTechnicalSection)
class GeneticTechnicalSectionAdmin(CamposCodificadosMixin, admin.ModelAdmin):
    list_display = ('title', 'genetic_line', 'order', 'is_active')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active', 'genetic_line')
    search_fields = ('title',)
    prepopulated_fields = {'slug': ('title',)}
    inlines = (GeneticTechnicalItemInline,)

# GE-03 | Contenidos técnicos
@admin.register(GeneticTechnicalItem)
class GeneticTechnicalItemAdmin(CamposCodificadosMixin, admin.ModelAdmin):
    list_display = (
        'imagen_lista', 'title', 'section',
        'label', 'document', 'order', 'is_active',
    )
    list_display_links = ('imagen_lista', 'title')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active', 'section')
    search_fields = (
        'title', 'description', 'source_name', 'source_role',
    )
    list_select_related = ('section', 'document')
    readonly_fields = (
        'imagen_comparacion', 'created_at', 'updated_at',
    )
    fieldsets = (
        ('GE-03 · Pestaña', {'fields': (
            'section', 'label', 'title',
        )}),
        ('GE-03-IMG-01 · Ficha visual', {'fields': (
            'badge_text', 'source_name', 'source_role',
            'image', 'imagen_comparacion',
        )}),
        ('GE-03 · Contenido', {'fields': ('description', 'document')}),
        ('Publicación', {'fields': ('order', 'is_active')}),
        ('Registro', {'classes': ('collapse',), 'fields': (
            'created_at', 'updated_at',
        )}),
    )

    @admin.display(description='GE-03 · Imagen')
    def imagen_lista(self, obj):
        return miniatura(obj.image)

    @admin.display(description='GE-03-IMG-01 · Miniaturas [GeneticTechnicalItem.image]')
    def imagen_comparacion(self, obj):
        return comparar(
            obj.image if obj else None,
            DEFAULT_ITEM, 'GE-03-IMG-01', 125
        )
