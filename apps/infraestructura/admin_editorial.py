"""Administración de contenidos editables de Instalaciones, sin alterar el admin anterior."""
from django.contrib import admin
from django.utils.html import format_html
from .models import Facility, FacilityPage, FacilityAccordionItem, FacilityMetric

def safe_preview(file):
    if not file:
        return 'Sin imagen (se muestra el respaldo estático)'
    try:
        return format_html('<img src="{}" style="height:60px;max-width:110px;object-fit:contain">', file.url)
    except (AttributeError, ValueError):
        return 'Sin imagen'

@admin.register(FacilityPage)
class FacilityPageAdmin(admin.ModelAdmin):
    readonly_fields = ('hero_preview', 'intro_preview', 'closing_preview')
    fieldsets = (
        ('IN-01 · Portada', {'fields': ('page_title', 'hero_heading', 'hero_image', 'hero_preview')}),
        ('IN-02 · Presentación de infraestructura', {'fields': ('intro_eyebrow', 'intro_heading', 'intro_description', 'intro_image', 'intro_preview', 'intro_decoration_image', 'intro_cta_text', 'intro_cta_url', 'intro_video_text', 'intro_video_url')}),
        ('IN-03 · Franja de respaldo', {'fields': ('strip_text', 'strip_highlight', 'strip_icon_image', 'strip_decoration_image')}),
        ('IN-04 · Encabezado de instalaciones', {'fields': ('cards_heading', 'cards_description'), 'description': 'Las tarjetas se gestionan desde Instalaciones (Facility), no aquí.'}),
        ('IN-05 · Infraestructura con propósito', {'fields': ('purpose_eyebrow', 'purpose_heading', 'purpose_description', 'purpose_cta_text', 'purpose_cta_url', 'purpose_figure_image', 'purpose_decoration_image'), 'description': 'El acordeón se administra desde Argumentos de infraestructura.'}),
        ('IN-07 · Banner del equipo', {'fields': ('closing_heading', 'closing_cta_text', 'closing_cta_url', 'closing_banner_image', 'closing_preview', 'closing_decoration_image', 'closing_icon_image')}),
    )
    def has_add_permission(self, request):
        return super().has_add_permission(request) and not FacilityPage.objects.exists()
    def has_delete_permission(self, request, obj=None):
        return False
    @admin.display(description='Vista previa de portada')
    def hero_preview(self, obj):
        return safe_preview(obj.hero_image)
    @admin.display(description='Vista previa de presentación')
    def intro_preview(self, obj):
        return safe_preview(obj.intro_image)
    @admin.display(description='Vista previa de banner')
    def closing_preview(self, obj):
        return safe_preview(obj.closing_banner_image)

@admin.register(FacilityAccordionItem)
class FacilityAccordionItemAdmin(admin.ModelAdmin):
    list_display = ('title', 'icon_class', 'order', 'is_active')
    list_editable = ('order', 'is_active')
    search_fields = ('title', 'description')
    list_filter = ('is_active',)

@admin.register(FacilityMetric)
class FacilityMetricAdmin(admin.ModelAdmin):
    list_display = ('label', 'value', 'suffix', 'order', 'is_active')
    list_editable = ('order', 'is_active')
    search_fields = ('label',)
    list_filter = ('is_active',)

# Añadir el campo de icono al formulario de instalación ya registrado sin sustituirlo.
facility_admin = admin.site._registry.get(Facility)
if facility_admin is not None and getattr(facility_admin, 'fieldsets', None):
    if 'icon_image' not in str(facility_admin.fieldsets):
        facility_admin.fieldsets = (*facility_admin.fieldsets, ('Icono de la tarjeta', {'fields': ('icon_image',), 'description': 'Opcional: si se deja vacío, se mostrará el icono de static.'}))
