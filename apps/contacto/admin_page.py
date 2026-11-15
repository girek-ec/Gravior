"""GRAVIOR | Panel editorial de Contacto CO-01 a CO-05.
Miniaturas MEDIA y STATIC lado a lado; modelos y mensajes intactos.
"""
from django import forms
from django.db import models
from django.contrib import admin
from django.contrib.staticfiles import finders
from django.contrib.staticfiles.storage import staticfiles_storage
from django.urls import NoReverseMatch, reverse
from django.utils.html import format_html, format_html_join

from apps.core.models import SiteConfiguration
from .models import ContactPage

# Respaldo STATIC exacto utilizado por templates/gravior/contacto.html.
STATIC_CONTACTO = {
    'hero': 'gravior/contact/hero-default.webp',
    'tab': 'gravior/contact/contacto.webp',
    'banner': 'gravior/contact/banner-default.webp',
    'form_decoration': 'gravior/contact/form-decoration-default.webp',
}


def _url_media(archivo):
    """Devuelve URL MEDIA real o cadena vacía si aún no se cargó la imagen."""
    if not archivo:
        return ''
    try:
        return archivo.url
    except (ValueError, AttributeError, OSError):
        return ''


def _url_static(ruta):
    """Comprueba si existe el respaldo STATIC antes de mostrar la miniatura."""
    if not ruta:
        return ''
    try:
        if not finders.find(ruta):
            return ''
        return staticfiles_storage.url(ruta)
    except (ValueError, KeyError, OSError):
        return ''


def _miniatura_imagen(titulo, url, ruta, mensaje):
    """Miniatura compacta con su ruta, sin alterar el archivo original."""
    if url:
        contenido = format_html(
            '<img src="{}" alt="{}" loading="lazy" '
            'style="display:block;width:100%;height:90px;object-fit:contain;">',
            url, titulo,
        )
    else:
        contenido = format_html(
            '<span style="padding:8px;font-size:11px;color:#777;text-align:center;">{}</span>',
            mensaje,
        )
    return format_html(
        '<div style="flex:0 0 160px;width:160px;min-width:160px;max-width:160px;white-space:normal;">'
        '<div style="font-size:11px;font-weight:600;margin-bottom:4px;">{}</div>'
        '<div style="display:flex;align-items:center;justify-content:center;width:160px;height:92px;'
        'border:1px solid #ddd;border-radius:5px;overflow:hidden;background:#f8f8f8;">{}</div>'
        '<div style="font-size:10px;color:#777;margin-top:4px;overflow-wrap:anywhere;">{}</div>'
        '</div>', titulo, contenido, ruta,
    )


def _vista_imagen(archivo, ruta_static):
    """Dos miniaturas visibles en paralelo: MEDIA a la izquierda y STATIC a la derecha."""
    media_url = _url_media(archivo)
    static_url = _url_static(ruta_static)
    media = _miniatura_imagen(
        'MEDIA · Cargada', media_url,
        getattr(archivo, 'name', '') if media_url else 'Sin imagen cargada',
        'No se ha subido fotografía',
    )
    static = _miniatura_imagen(
        'STATIC · Predeterminada', static_url, ruta_static,
        'No se encontró el archivo de respaldo',
    )
    return format_html(
        '<div style="display:flex;flex-direction:row;flex-wrap:nowrap;gap:12px;'
        'align-items:flex-start;width:max-content;max-width:100%;overflow-x:auto;">{}{}</div>',
        media, static,
    )




def _admin_link(nombre, etiqueta):
    try:
        url = reverse(nombre)
    except NoReverseMatch:
        return etiqueta
    return format_html('<a href="{}" style="font-weight:600;">{}</a>', url, etiqueta)


class _CamposCompactosMixin:
    """Campos de texto horizontales y bajos; no afecta imágenes ni selects."""
    def formfield_for_dbfield(self, db_field, request, **kwargs):
        campo = super().formfield_for_dbfield(db_field, request, **kwargs)
        if campo is None:
            return None
        if isinstance(db_field, models.ImageField):
            referencias = {
                'hero_image': 'CO-01 · Fotografía de portada',
                'section_background_image': 'CO-03 · Banner panorámico',
                'form_decoration_image': 'CO-04 · Decoración del formulario',
                            }
            nombre = referencias.get(db_field.name)
            if nombre:
                campo.label = f'{nombre} [{db_field.model.__name__}.{db_field.name}]'
        widget = campo.widget
        if isinstance(widget, forms.Textarea):
            widget.attrs.update({
                'rows': 3,
                'cols': 105,
                'style': 'width:100%;max-width:100%;min-height:70px;height:76px;resize:vertical;box-sizing:border-box;',
            })
        elif isinstance(widget, forms.TextInput):
            widget.attrs.update({
                'style': 'width:100%;max-width:100%;height:36px;box-sizing:border-box;',
            })
        return campo


@admin.register(ContactPage)
class ContactPageAdmin(_CamposCompactosMixin, admin.ModelAdmin):
    """Admin: /admin/contacto/contactpage/ (solo contenido editorial)."""
    fieldsets = (
        ('GUÍA · Mapa de las secciones del HTML', {
            'fields': ('mapa_secciones',),
            'description': 'Ubica los datos de CO-01 a CO-05 y sus respectivos administradores.',
        }),
        ('CO-01 · Portada: título, subtítulo y fotografía', {
            'fields': ('page_title', 'hero_heading', 'hero_image', 'preview_hero'),
            'description': 'Se muestra la fotografía subida; si falta, se utiliza hero-default.webp.',
        }),
        ('CO-02 · Departamentos (CG-03 y CG-WA-01–04)', {
            'fields': ('marquee_text', 'administrar_whatsapp'),
            'description': 'ÚNICA FUENTE: Configuración general. Allí están números, mensajes, fotografías, títulos, descripciones y visibilidad de cada pestaña. No existe un segundo formulario de canales.',
        }),
        ('CO-03 · Banner intermedio: imagen panorámica', {
            'fields': ('section_background_image', 'preview_background'),
        }),
        ('CO-04 · Formulario: título, decoración y motivos', {
            'fields': ('form_heading', 'form_decoration_image', 'preview_decoration', 'administrar_motivos'),
            'description': 'Los campos, CSRF, validaciones, honeypot y buzón de mensajes permanecen intactos.',
        }),
        ('CO-05 · Ubicación y mapa: rótulos públicos', {
            'fields': ('map_eyebrow', 'map_button_text', 'map_phone_prompt', 'administrar_configuracion'),
            'description': 'La razón social, dirección, ubicación, Google Maps y teléfono se administran en Configuración general (core).',
        }),
    )
    readonly_fields = (
        'mapa_secciones', 'preview_hero', 'preview_background', 'preview_decoration',
        'administrar_whatsapp', 'administrar_motivos', 'administrar_configuracion',
    )

    def has_add_permission(self, request):
        return super().has_add_permission(request) and not ContactPage.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

    @admin.display(description='Secciones reales y fuente de administración')
    def mapa_secciones(self, obj):
        motivos = _admin_link('admin:contacto_contactreason_changelist', 'Motivos de consulta')
        config = _admin_link('admin:core_siteconfiguration_changelist', 'Configuración general')
        filas = [
            ('CO-01', 'Portada (título, encabezado e imagen)', 'Contenido de Contacto'),
            ('CO-02', 'Pestañas, imágenes, teléfonos y WhatsApp', format_html('Solo {} · CG-03 y CG-WA-01–04', config)),
            ('CO-03', 'Banner panorámico', 'Contenido de Contacto'),
            ('CO-04', 'Título e imagen del formulario; motivos', format_html('Contenido de Contacto · {}', motivos)),
            ('CO-05', 'Textos de ubicación; dirección, mapa y teléfono', format_html('Contenido de Contacto · {}', config)),
        ]
        cuerpo = format_html_join('',
            '<tr><td style="padding:7px 10px;border-bottom:1px solid #ddd;font-weight:700;">{}</td>'
            '<td style="padding:7px 10px;border-bottom:1px solid #ddd;">{}</td>'
            '<td style="padding:7px 10px;border-bottom:1px solid #ddd;">{}</td></tr>',
            filas)
        return format_html(
            '<div style="width:100%;max-width:1000px;overflow-x:auto;">'
            '<table style="border-collapse:collapse;width:100%;font-size:12px;line-height:1.45;">'
            '<thead><tr style="background:#f4f4f4;text-align:left;">'
            '<th style="padding:7px 10px;">Código</th><th style="padding:7px 10px;">Contenido en la web</th>'
            '<th style="padding:7px 10px;">Dónde se administra</th></tr></thead>'
            '<tbody>{}</tbody></table></div>', cuerpo,
        )

    @admin.display(description='Miniaturas MEDIA / STATIC')
    def preview_hero(self, obj):
        return _vista_imagen(getattr(obj, 'hero_image', None), STATIC_CONTACTO['hero'])

    @admin.display(description='Miniaturas MEDIA / STATIC')
    def preview_background(self, obj):
        return _vista_imagen(getattr(obj, 'section_background_image', None), STATIC_CONTACTO['banner'])

    @admin.display(description='Miniaturas MEDIA / STATIC')
    def preview_decoration(self, obj):
        return _vista_imagen(getattr(obj, 'form_decoration_image', None), STATIC_CONTACTO['form_decoration'])

    @admin.display(description='Editar imágenes de WhatsApp de CO-02')
    def administrar_whatsapp(self, obj):
        return _admin_link('admin:core_siteconfiguration_changelist', 'Abrir WhatsApp por departamento en Configuración general')

    @admin.display(description='Editar motivos de CO-04')
    def administrar_motivos(self, obj):
        return _admin_link('admin:contacto_contactreason_changelist', 'Abrir Motivos de consulta')

    @admin.display(description='Datos corporativos de CO-05 y WhatsApp de CO-02')
    def administrar_configuracion(self, obj):
        return _admin_link('admin:core_siteconfiguration_changelist', 'Abrir Configuración general')
