from django import forms
from django.contrib import admin
from django.utils.html import format_html
from .models import Facility, FacilityCategory, FacilityGallery, FacilityAccordionItem, FacilityMetric


# IN-04 | Campos de texto horizontales y de poca altura.
class FacilityCategoryForm(forms.ModelForm):
    class Meta:
        model = FacilityCategory
        fields = '__all__'
        widgets = {
            'summary': forms.Textarea(attrs={'rows': 2, 'class': 'gravior-compact-textarea', 'placeholder': 'Descripción breve de la categoría'}),
            'description': forms.Textarea(attrs={'rows': 3, 'class': 'gravior-compact-textarea', 'placeholder': 'Descripción ampliada, si corresponde'}),
        }


@admin.register(FacilityCategory)
class FacilityCategoryAdmin(admin.ModelAdmin):
    """Un registro por categoría: título, fotografía y contenido de la tarjeta."""
    form = FacilityCategoryForm
    list_display = ('photo', 'name', 'title', 'order', 'is_active')
    list_display_links = ('photo', 'name')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name', 'title', 'summary', 'description')
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ('image_preview', 'created_at', 'updated_at')
    fieldsets = (
        ('IN-04 · Categoría e instalación', {'fields': ('name', 'title', 'slug', 'summary', 'description')}),
        ('IN-04 · Fotografía y vídeo', {'fields': (('main_image', 'image_preview'), 'video_url')}),
        ('Publicación', {'fields': (('order', 'is_active'),)}),
        ('Sistema', {'classes': ('collapse',), 'fields': ('created_at', 'updated_at')}),
    )

    class Media:
        css = {'all': ('infraestructura/admin_instalaciones.css',)}

    @staticmethod
    def _thumbnail(field, width=90, height=60):
        if not field:
            return 'Sin fotografía'
        try:
            return format_html(
                '<a href="{}" target="_blank" rel="noopener noreferrer" title="Ver fotografía">'
                '<img src="{}" alt="Vista previa" style="display:block;width:{}px;max-width:100%;height:{}px;'
                'object-fit:cover;border:1px solid #ddd;border-radius:7px;background:#f7f7f7;" />'
                '</a>', field.url, field.url, width, height,
            )
        except (ValueError, AttributeError):
            return 'Sin fotografía'

    @admin.display(description='Fotografía')
    def photo(self, obj):
        return self._thumbnail(obj.main_image if obj else None, width=90, height=60)

    @admin.display(description='Vista previa · imagen principal')
    def image_preview(self, obj):
        return self._thumbnail(obj.main_image if obj else None, width=260, height=155)


# Conserva la edición de contenido general de Instalaciones (IN-01 a IN-07).
from . import admin_editorial  # noqa: E402,F401

# Se ocultan los registros antiguos sin eliminar datos ni fotos de la base de datos.
for legacy_model in (Facility, FacilityGallery, FacilityAccordionItem, FacilityMetric):
    if admin.site.is_registered(legacy_model):
        admin.site.unregister(legacy_model)
