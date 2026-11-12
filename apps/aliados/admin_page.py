"""Admin del único registro editable de la página Aliados."""
from django.contrib import admin
from django.utils.html import format_html
from .models import PartnerPage


def preview(img):
    if not img:
        return 'Sin imagen: se muestra la alternativa de static.'
    try:
        return format_html('<img src="{}" style="max-width:180px;max-height:100px;object-fit:contain">', img.url)
    except (ValueError, AttributeError):
        return 'La imagen no tiene una vista previa disponible.'


@admin.register(PartnerPage)
class PartnerPageAdmin(admin.ModelAdmin):
    readonly_fields = ('hero_preview', 'intro_preview', 'proof_preview')
    fieldsets = (
        ('AL-01 · Portada', {'fields': ('page_title', 'hero_heading', 'hero_image', 'hero_preview')}),
        ('AL-02 · Presentación', {'fields': ('decoration_image', 'intro_image', 'intro_preview', 'intro_eyebrow', 'intro_heading', 'intro_description', 'primary_button_text', 'primary_button_url', 'secondary_button_text', 'secondary_button_url', 'proof_image', 'proof_preview', 'proof_highlight', 'proof_caption')}),
        ('AL-03 · Tarjetas', {'fields': ('cards_heading', 'cards_description'), 'description': 'Para añadir o editar tarjetas usa Aliados estratégicos. No se mostrarán empresas ficticias.'}),
    )

    def has_add_permission(self, request):
        return super().has_add_permission(request) and not PartnerPage.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

    @admin.display(description='Vista previa portada')
    def hero_preview(self, obj):
        return preview(obj.hero_image)

    @admin.display(description='Vista previa intro')
    def intro_preview(self, obj):
        return preview(obj.intro_image)

    @admin.display(description='Vista previa sello')
    def proof_preview(self, obj):
        return preview(obj.proof_image)
