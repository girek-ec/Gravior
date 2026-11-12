"""Administración editorial de CO-01 a CO-05; no modifica el buzón ni los mensajes."""
from django.contrib import admin
from django.utils.html import format_html
from .models import ContactPage, ContactChannel

def preview(image):
    if not image:
        return 'Sin imagen: se utiliza la fotografía de respaldo en static.'
    try:
        return format_html('<img src="{}" style="max-height:100px;max-width:190px;object-fit:contain" alt="">', image.url)
    except (ValueError, AttributeError):
        return 'No se pudo generar la vista previa.'

@admin.register(ContactPage)
class ContactPageAdmin(admin.ModelAdmin):
    fieldsets = (
        ('CO-01 · Portada', {'fields': ('page_title', 'hero_heading', 'hero_image', 'preview_hero')}),
        ('CO-02 · Canales de contacto', {'fields': ('marquee_text',), 'description': 'Las pestañas se administran como canales independientes.'}),
        ('CO-03 · Banner intermedio', {'fields': ('section_background_image', 'preview_background')}),
        ('CO-04 · Formulario', {'fields': ('form_heading', 'form_decoration_image', 'preview_decoration'), 'description': 'No se modifican campos, validaciones ni recepción de mensajes.'}),
        ('CO-05 · Mapa y contacto', {'fields': ('map_eyebrow', 'map_button_text', 'map_phone_prompt'), 'description': 'Dirección, teléfono y URL de Google Maps provienen de Configuración general.'}),
    )
    readonly_fields = ('preview_hero', 'preview_background', 'preview_decoration')
    def has_add_permission(self, request):
        return super().has_add_permission(request) and not ContactPage.objects.exists()
    def has_delete_permission(self, request, obj=None):
        return False
    @admin.display(description='Imagen actual')
    def preview_hero(self, obj):
        return preview(obj.hero_image)
    @admin.display(description='Imagen actual')
    def preview_background(self, obj):
        return preview(obj.section_background_image)
    @admin.display(description='Imagen actual')
    def preview_decoration(self, obj):
        return preview(obj.form_decoration_image)

@admin.register(ContactChannel)
class ContactChannelAdmin(admin.ModelAdmin):
    list_display = ('name', 'heading', 'email', 'phone', 'order', 'is_active')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name', 'heading', 'description', 'email')
    readonly_fields = ('preview_tab', 'preview_tab_decoration')
    fieldsets = (
        ('Pestaña de contacto', {'fields': ('name', 'heading', 'description', 'email', 'phone')}),
        ('Fotografías', {'fields': (('tab_image', 'preview_tab'), ('tab_decoration_image', 'preview_tab_decoration'))}),
        ('Botón', {'fields': ('button_text', 'button_url'), 'description': 'Por defecto conduce al formulario. No configurar enlaces ficticios.'}),
        ('Publicación', {'fields': ('order', 'is_active')}),
    )
    @admin.display(description='Foto')
    def preview_tab(self, obj):
        return preview(obj.tab_image)
    @admin.display(description='Decoración')
    def preview_tab_decoration(self, obj):
        return preview(obj.tab_decoration_image)
