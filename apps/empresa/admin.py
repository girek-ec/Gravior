"""GRAVIOR · Nosotros: contenido real NO-01 a NO-06 e información compartida."""
from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html
from apps.core.admin_utils import SingletonAdminMixin
from apps.core.models import CallToAction
from .models import AboutPage, CorporateValue, GroupBrand

@admin.register(AboutPage)
class AboutPageAdmin(SingletonAdminMixin, admin.ModelAdmin):
    readonly_fields = ('group_brands_admin_link', 'about_contact_link', 'created_at', 'updated_at')
    fieldsets = (
        ('NO-01 · Portada e introducción', {'fields': ('page_title', 'intro', 'main_image')}),
        ('NO-02 · Nuestra visión y propuesta de valor', {'fields': (
            'vision_section_label', 'value_proposition', 'vision',
            'secondary_image', 'vision_decoration_image', 'solutions_button_text',
        ), 'description': 'Fotografía principal y decoración de Nosotros. La primera usa STATIC si está vacía; la segunda solo se muestra si se carga. El botón dirige a Genética.'}),
        ('NO-03 · Propósito institucional', {'fields': ('purpose', 'purpose_graphic_image', 'purpose_decoration_image'),
            'description': 'Se muestra cuando el propósito tiene texto. Las dos imágenes tienen respaldo STATIC. El logotipo al final de la frase procede de Configuración general.'}),
        ('NO-04 · Lo que hacemos', {'fields': ('work_title', 'work_description'),
            'description': 'Los elementos de las tarjetas se editan en Empresa > Lo que hacemos. El bloque requiere valores activos.'}),
        ('NO-05 · Por qué GRAVIOR', {'fields': ('why_label', 'why_title', 'client_commitment', 'why_image', 'about_contact_link'),
            'description': 'Los diferenciales se editan en Inicio > Diferenciales. El enlace comercial se administra en Configuración > Llamados a la acción (about_contact).'}),
        ('NO-06 · Marcas del Grupo GRAVIOR', {'fields': ('show_group_brands', 'group_brands_label', 'group_brands_title', 'group_brands_description', 'group_brands_admin_link'),
            'description': 'La sección se muestra únicamente si está activada y existen marcas activas con imagen.'}),
        ('IN-03 · Contenido compartido con Inicio', {'fields': ('company_description', 'corporate_video_url'),
            'description': 'Descripción visible en Sobre GRAVIOR del inicio y utilizada por SEO automático de Nosotros; vídeo visible en el inicio. No son bloques adicionales de Nosotros.'}),
        ('SEO', {'classes': ('collapse',), 'fields': ('seo_title', 'seo_description')}),
        ('Registro', {'classes': ('collapse',), 'fields': ('created_at', 'updated_at')}),
    )

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        field = super().formfield_for_dbfield(db_field, request, **kwargs)
        if field is not None and db_field.name == 'secondary_image':
            field.label = 'Fotografía principal de Nuestra visión'
            field.help_text = 'Fotografía utilizada en NO-02. Si está vacía, se utiliza el respaldo STATIC. JPG, PNG o WebP; máx. 3 MB.'
        return field

    @admin.display(description='Administrar marcas del grupo')
    def group_brands_admin_link(self, obj):
        return format_html('<a href="{}">Abrir listado de marcas del grupo</a>', reverse('admin:empresa_groupbrand_changelist'))

    @admin.display(description='NO-05 · Enlace comercial (about_contact)')
    def about_contact_link(self, obj):
        cta = CallToAction.objects.filter(code='about_contact').first()
        if cta is None:
            return format_html('No configurado. <a href="{}">Administrar llamados a la acción</a>', reverse('admin:core_calltoaction_changelist'))
        return format_html('<a href="{}">{}</a> · {} · {}', reverse('admin:core_calltoaction_change', args=[cta.pk]), cta.button_text, cta.button_url, 'Activo' if cta.is_active else 'Inactivo')


@admin.register(CorporateValue)
class CorporateValueAdmin(admin.ModelAdmin):
    list_display = ('image_preview', 'name', 'icon_class', 'order', 'is_active')
    list_display_links = ('image_preview', 'name')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name', 'description')
    readonly_fields = ('image_preview', 'created_at', 'updated_at')
    fieldsets = (
        ('NO-04 · Contenido de la tarjeta', {'fields': (
            'name', 'description', 'icon_class', 'image',
        )}),
        ('NO-04 · Orden y publicación', {'fields': ('order', 'is_active')}),
        ('Registro', {'classes': ('collapse',), 'fields': ('created_at', 'updated_at')}),
    )

    @admin.display(description='Fotografía MEDIA')
    def image_preview(self, obj):
        if not obj or not obj.image:
            return '—'
        return format_html('<img src="{}" alt="" style="height:50px;max-width:90px;object-fit:contain;">', obj.image.url)


@admin.register(GroupBrand)
class GroupBrandAdmin(admin.ModelAdmin):
    list_display = ('image_preview', 'name', 'order', 'is_active')
    list_display_links = ('image_preview', 'name')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name', 'description')
    readonly_fields = ('image_preview', 'created_at', 'updated_at')
    fieldsets = (
        ('NO-06 · Identidad de la marca', {'fields': ('name', 'image', 'description', 'website_url')}),
        ('NO-06 · Orden y publicación', {'fields': ('order', 'is_active')}),
        ('Registro', {'classes': ('collapse',), 'fields': ('created_at', 'updated_at')}),
    )
    @admin.display(description='Logotipo MEDIA')
    def image_preview(self, obj):
        if not obj or not obj.image:
            return '—'
        return format_html('<img src="{}" alt="{}" style="height:55px;max-width:110px;object-fit:contain;">', obj.image.url, obj.name)
