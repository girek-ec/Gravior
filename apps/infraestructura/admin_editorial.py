
"""GRAVIOR | Editor de contenido de Instalaciones, IN-01 a IN-06.
Las etiquetas y los respaldos STATIC se basan en instalaciones.html.
"""
from django import forms
from django.contrib import admin
from django.contrib.staticfiles import finders
from django.templatetags.static import static
from django.utils.html import format_html
from .models import FacilityPage

# MINIATURAS | Tamaños configurables
PREVIEW_WIDTH = 190   # Ancho de cada miniatura en píxeles
PREVIEW_HEIGHT = 105  # Alto de cada miniatura en píxeles
PREVIEW_GAP = 10      # Separación entre las dos miniaturas

# MEDIA / STATIC | Rutas copiadas literalmente del HTML final compartido.
# Las rutas están verificadas frente al STATIC de GRAVIOR.
STATIC_FALLBACKS = {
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
}
IMAGE_FIELDS = tuple(STATIC_FALLBACKS)



# MINIATURAS | Tarjeta compacta de tamaño fijo
def image_tile(label, image_url, state, detail, fit='cover'):
    if image_url:
        content = format_html(
            '<a href="{}" target="_blank" rel="noopener noreferrer" '
            'style="display:block;width:100%;height:100%;" title="Ver imagen completa">'
            '<img src="{}" alt="{}" loading="lazy" '
            'style="display:block;width:100%;height:100%;'
            'object-fit:{};object-position:center;">'
            '</a>',
            image_url, image_url, label, fit,
        )
    else:
        content = format_html(
            '<span style="display:flex;width:100%;height:100%;'
            'align-items:center;justify-content:center;'
            'color:#777;font-size:11px;">{}</span>',
            'Sin imagen',
        )

    return format_html(
        '<div style="flex:0 0 {}px;width:{}px;min-width:{}px;'
        'max-width:{}px;overflow:hidden;border:1px solid #ddd;'
        'border-radius:6px;box-sizing:border-box;'
        'background:var(--body-bg,#fff);">'
        '<div style="padding:6px 8px;display:flex;'
        'justify-content:space-between;align-items:center;'
        'flex-wrap:wrap;gap:4px;font-size:11px;">'
        '<strong>{}</strong><b style="color:#882920;">{}</b></div>'
        '<div style="width:100%;height:{}px;overflow:hidden;'
        'background:#f3f3f3;">{}</div>'
        '<div style="padding:5px 8px;font-size:10px;'
        'overflow-wrap:anywhere;line-height:1.3;">{}</div>'
        '</div>',
        PREVIEW_WIDTH,
        PREVIEW_WIDTH,
        PREVIEW_WIDTH,
        PREVIEW_WIDTH,
        label,
        state,
        PREVIEW_HEIGHT,
        content,
        detail,
    )


# MINIATURAS | Comparación de las imágenes MEDIA y STATIC.
def compare_images(obj, field_name):
    image = getattr(obj, field_name, None) if obj is not None else None
    media_url = ''
    media_path = ''

    if image:
        try:
            media_url = image.url
            media_path = image.name
        except (AttributeError, ValueError, OSError):
            pass

    fallback_path = STATIC_FALLBACKS[field_name]
    static_url = ''

    try:
        if finders.find(fallback_path):
            static_url = static(fallback_path)
    except (OSError, ValueError):
        pass

    # Fotografías: llenar el recuadro.
    # Iconos y decoraciones: conservar la imagen completa.
    fit = 'contain' if (
        'icon' in field_name or 'decoration' in field_name
    ) else 'cover'

    media_card = image_tile(
        'Imagen subida · MEDIA',
        media_url,
        'EN USO' if media_url else 'SIN SUBIR',
        media_path if media_url else 'No hay fotografía subida',
        fit,
    )

    if media_url:
        static_state = 'RESPALDO' if static_url else 'NO ENCONTRADA'
    else:
        static_state = 'EN USO' if static_url else 'NO ENCONTRADA'

    static_card = image_tile(
        'Imagen de respaldo · STATIC',
        static_url,
        static_state,
        fallback_path if static_url else f'No se encontró: {fallback_path}',
        fit,
    )


    # MEDIA y STATIC siempre una al lado de otra.
    # Si la pantalla es estrecha, permite desplazamiento horizontal.
    return format_html(
        '<div style="display:flex;flex-wrap:nowrap;'
        'align-items:flex-start;gap:{}px;'
        'width:max-content;max-width:100%;'
        'overflow-x:auto;box-sizing:border-box;'
        'padding-bottom:3px;">{}{}</div>',
        PREVIEW_GAP,
        media_card,
        static_card,
    )



# FORMULARIO | Etiquetas correspondientes al HTML real.
class FacilityPageForm(forms.ModelForm):
    class Meta:
        model = FacilityPage
        fields = '__all__'

        # No se modifican nombres de campos de la base de datos.
        labels = {
            # IN-01 | Portada
            'page_title': '01 · Etiqueta de portada (H1)',
            'hero_heading': '01 · Título principal de portada (H2)',
            'hero_image': '01 · Fotografía de portada',

            # IN-02 | Presentación de infraestructura
            'intro_eyebrow': '02 · Etiqueta superior',
            'intro_heading': '02 · Título principal',
            'intro_description': '02 · Párrafo descriptivo',
            'intro_image': '02 · Fotografía principal',
            'intro_decoration_image': '02 · Imagen decorativa superpuesta',
            'intro_cta_text': '02 · Texto del botón principal',
            'intro_cta_url': '02 · URL del botón principal',
            'intro_video_text': '02 · Texto del enlace de vídeo',
            'intro_video_url': '02 · URL del vídeo oficial',

            # IN-03 | Franja de respaldo
            'strip_decoration_image': '03 · Imagen decorativa lateral',
            'strip_icon_image': '03 · Icono junto a la frase',
            'strip_text': '03 · Frase principal',
            'strip_highlight': '03 · Frase destacada',

            # IN-04 | Áreas de infraestructura
            'cards_heading': '04 · Título del encabezado de áreas',
            'cards_description': '04 · Descripción del encabezado',

            # IN-05 | Infraestructura con propósito
            'purpose_eyebrow': '05 · Etiqueta superior',
            'purpose_heading': '05 · Título principal',
            'purpose_description': '05 · Párrafo descriptivo',
            'purpose_cta_text': '05 · Texto del enlace',
            'purpose_cta_url': '05 · URL del enlace',
            'purpose_decoration_image': '05 · Imagen decorativa lateral',
            'purpose_figure_image': '05 · Fotografía junto al texto',

            # IN-06 | Banner de equipo
            'closing_decoration_image': '06 · Imagen decorativa lateral',
            'closing_banner_image': '06 · Fotografía panorámica',
            'closing_icon_image': '06 · Icono junto al mensaje',
            'closing_heading': '06 · Mensaje principal',
            'closing_cta_text': '06 · Texto del enlace al equipo',
            'closing_cta_url': '06 · URL del enlace al equipo',
        }

        # Altura de los campos de descripción.
        widgets = {
            'intro_description': forms.Textarea(attrs={
                'rows': 3,
                'class': 'grv-compact-textarea',
            }),
            'cards_description': forms.Textarea(attrs={
                'rows': 2,
                'class': 'grv-compact-textarea',
            }),
            'purpose_description': forms.Textarea(attrs={
                'rows': 3,
                'class': 'grv-compact-textarea',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Campos anchos, sin aumentar su altura.
        for field in self.fields.values():
            if isinstance(
                field.widget,
                (forms.TextInput, forms.URLInput, forms.Textarea)
            ):
                field.widget.attrs['style'] = (
                    'width:100%;max-width:100%;box-sizing:border-box;'
                )


# ADMIN | Contenido general de Instalaciones.
@admin.register(FacilityPage)
class FacilityPageAdmin(admin.ModelAdmin):
    form = FacilityPageForm

    readonly_fields = tuple(
        'preview_' + field for field in IMAGE_FIELDS
    )

    fieldsets = (
        # IN-01 | Portada
        ('IN-01 · Portada', {
            'fields': (
                'page_title',
                'hero_heading',
                'hero_image',
                'preview_hero_image',
            ),
        }),

        # IN-02 | Presentación de infraestructura
        ('IN-02 · Presentación de infraestructura', {
            'fields': (
                'intro_eyebrow',
                'intro_heading',
                'intro_description',
                'intro_image',
                'preview_intro_image',
                'intro_decoration_image',
                'preview_intro_decoration_image',
                'intro_cta_text',
                'intro_cta_url',
                'intro_video_text',
                'intro_video_url',
            ),
        }),

        # IN-03 | Franja de respaldo
        ('IN-03 · Franja de respaldo', {
            'fields': (
                'strip_text',
                'strip_highlight',
                'strip_icon_image',
                'preview_strip_icon_image',
                'strip_decoration_image',
                'preview_strip_decoration_image',
            ),
        }),

        # IN-04 | Encabezado de áreas
        ('IN-04 · Encabezado de áreas de infraestructura', {
            'fields': (
                'cards_heading',
                'cards_description',
            ),
            'description': (
                'Las tarjetas se administran en Categorías de instalaciones. '
                'Este formulario solo controla el encabezado.'
            ),
        }),

        # IN-05 | Infraestructura con propósito
        ('IN-05 · Infraestructura con propósito', {
            'fields': (
                'purpose_eyebrow',
                'purpose_heading',
                'purpose_description',
                'purpose_cta_text',
                'purpose_cta_url',
                'purpose_figure_image',
                'preview_purpose_figure_image',
                'purpose_decoration_image',
                'preview_purpose_decoration_image',
            ),
        }),

        # IN-06 | Banner de equipo
        ('IN-06 · Banner de equipo', {
            'fields': (
                'closing_heading',
                'closing_cta_text',
                'closing_cta_url',
                'closing_banner_image',
                'preview_closing_banner_image',
                'closing_decoration_image',
                'preview_closing_decoration_image',
                'closing_icon_image',
                'preview_closing_icon_image',
            ),
        }),
    )

    # Conserva los estilos compactos del administrador actual.
    class Media:
        css = {
            'all': (
                'infraestructura/admin_contenido_instalaciones.css',
            )
        }

    # Solo puede existir una configuración editorial.
    def has_add_permission(self, request):
        return (
            super().has_add_permission(request)
            and not FacilityPage.objects.exists()
        )

    def has_delete_permission(self, request, obj=None):
        return False


# REGISTRO | Vista previa para cada una de las diez imágenes.
def make_preview(field_name):
    def preview(self, obj):
        return compare_images(obj, field_name)

    preview.short_description = 'Vista previa · MEDIA / STATIC'
    return preview


for image_field in IMAGE_FIELDS:
    setattr(
        FacilityPageAdmin,
        'preview_' + image_field,
        make_preview(image_field)
    )
