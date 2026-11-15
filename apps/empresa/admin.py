"""GRAVIOR · Nosotros: NO-01 a NO-05, sin duplicar campos de Contacto."""
from django import forms
from django.contrib import admin
from django.utils.html import format_html
from apps.core.admin_utils import SingletonAdminMixin
from apps.core.admin_editorial_organizado import comparar_imagen
from apps.contacto.models import ContactPage
from .models import AboutPage, CorporateValue


class AboutPageAdminForm(forms.ModelForm):
    # Conserva las imágenes ya existentes en ContactPage, sin mover datos,
    # crear un nuevo campo en la base o modificar otros módulos.
    vision_image_contact = forms.ImageField(
        label='NO-02 · Fotografía principal [ContactPage.nosotros_vision_image]', required=False)
    vision_decoration_contact = forms.ImageField(
        label='NO-02 · Imagen decorativa [ContactPage.nosotros_vision_decoration_image]', required=False)

    class Meta:
        model = AboutPage
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        page = ContactPage.objects.order_by('pk').first()
        if page:
            self.fields['vision_image_contact'].initial = page.nosotros_vision_image
            self.fields['vision_decoration_contact'].initial = page.nosotros_vision_decoration_image


@admin.register(AboutPage)
class AboutPageAdmin(SingletonAdminMixin, admin.ModelAdmin):
    form = AboutPageAdminForm
    readonly_fields = ('vision_media_comparacion', 'vision_decoration_comparacion',
                       'created_at', 'updated_at')
    fieldsets = (
        ('NO-01 · Portada e introducción', {'fields': (
            'page_title', 'intro', 'main_image',
        )}),
        ('NO-02 · Nuestra visión y propuesta de valor', {'fields': (
            'vision_section_label', 'value_proposition', 'vision',
            'vision_image_contact', 'vision_media_comparacion',
            'vision_decoration_contact', 'vision_decoration_comparacion',
            'secondary_image', 'solutions_button_text',
        ), 'description': 'Las imágenes especiales NO-02 se conservan en ContactPage para respetar los archivos existentes; se editan aquí. La foto secundaria de About funciona como respaldo.'}),
        ('NO-03 · Propósito institucional', {'fields': ('purpose',)}),
        ('NO-04 · Lo que hacemos', {'fields': ('work_title', 'work_description'),
                                  'description': 'Los elementos de las tarjetas se editan en Empresa > Lo que hacemos.'}),
        ('NO-05 · Por qué GRAVIOR', {'fields': (
            'why_label', 'why_title', 'client_commitment', 'why_image',
        ), 'description': 'Las tarjetas diferenciales se editan en Inicio > Diferenciales.'}),
        ('Contenido complementario / compatibilidad', {'classes': ('collapse',),
            'fields': ('company_description', 'video_button_text', 'corporate_video_url',
                       'team_title', 'team_button_text', 'team_banner_image'),
            'description': 'Campos conservados por compatibilidad. No representan bloques independientes adicionales en el HTML actual.'}),
        ('SEO (sin modificar en esta etapa)', {'classes': ('collapse',),
            'fields': ('seo_title', 'seo_description')}),
        ('Registro', {'classes': ('collapse',), 'fields': ('created_at', 'updated_at')}),
    )

    @admin.display(description='NO-02 · Imagen principal: MEDIA / STATIC')
    def vision_media_comparacion(self, obj):
        page = ContactPage.objects.order_by('pk').first()
        return comparar_imagen(page.nosotros_vision_image if page else None,
                               'crafto/gravior/about/about-secondary.webp',
                               'nosotros_vision_image')

    @admin.display(description='NO-02 · Decoración: MEDIA / STATIC')
    def vision_decoration_comparacion(self, obj):
        page = ContactPage.objects.order_by('pk').first()
        return comparar_imagen(page.nosotros_vision_decoration_image if page else None,
                               '', 'nosotros_vision_decoration_image')

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        campo_map = {
            'vision_image_contact': 'nosotros_vision_image',
            'vision_decoration_contact': 'nosotros_vision_decoration_image',
        }
        cambios = [name for name in campo_map if name in form.changed_data]
        if cambios:
            page = ContactPage.get_current()
            for name in cambios:
                value = form.cleaned_data.get(name)
                setattr(page, campo_map[name], value if value is not False else None)
            page.save(update_fields=[campo_map[name] for name in cambios])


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
