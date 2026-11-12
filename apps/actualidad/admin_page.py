"""Editor único de Actualidad con secciones AC-01, AC-02 y AC-03."""
from django.contrib import admin
from django.utils.html import format_html
from .models import NewsPage

def preview(file):
    if not file:
        return 'Sin imagen: se utiliza la imagen predeterminada de static.'
    try:
        return format_html('<img src="{}" style="max-height:110px;max-width:210px;object-fit:contain" alt="">', file.url)
    except (ValueError, AttributeError):
        return 'Sin vista previa disponible.'

@admin.register(NewsPage)
class NewsPageAdmin(admin.ModelAdmin):
    readonly_fields = ('hero_preview', 'intro_preview', 'proof_preview')
    fieldsets = (
        ('AC-01 · Portada de Actualidad', {'fields': ('page_title', 'hero_heading', 'hero_image', 'hero_preview')}),
        ('AC-02 · Presentación de Actualidad', {'fields': ('decoration_image', 'intro_image', 'intro_preview', 'intro_eyebrow', 'intro_heading', 'intro_description', 'primary_button_text', 'primary_button_url', 'secondary_button_text', 'secondary_button_url', 'proof_image', 'proof_preview', 'proof_highlight', 'proof_caption')}),
        ('AC-03 · Noticias y artículos', {'fields': ('cards_heading', 'cards_description'), 'description': 'Para gestionar publicaciones y categorías, utiliza sus listados. Solo las publicadas y vigentes aparecen en la web.'}),
    )
    def has_add_permission(self, request):
        return super().has_add_permission(request) and not NewsPage.objects.exists()
    def has_delete_permission(self, request, obj=None):
        return False
    @admin.display(description='Vista previa portada')
    def hero_preview(self, obj):
        return preview(obj.hero_image)
    @admin.display(description='Vista previa presentación')
    def intro_preview(self, obj):
        return preview(obj.intro_image)
    @admin.display(description='Vista previa respaldo')
    def proof_preview(self, obj):
        return preview(obj.proof_image)
