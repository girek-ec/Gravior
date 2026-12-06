from django.contrib import admin
from django.conf import settings
from django.utils.html import format_html

from apps.core.admin_utils import SingletonAdminMixin
from .models import SiteConfiguration, CorporateEmail, SocialNetwork, CallToAction


# CG-01 | Configuración general y WhatsApp corporativo
@admin.register(SiteConfiguration)
class SiteConfigurationAdmin(SingletonAdminMixin, admin.ModelAdmin):
    list_display = ('company_name', 'phone', 'whatsapp_number', 'main_email')
    search_fields = ('company_name', 'legal_name', 'phone', 'main_email')
    readonly_fields = ('created_at', 'updated_at', 'logo_preview', 'logo_white_preview', 'isotype_preview', 'contact_smtp_sender')
    fieldsets = (
        ('CG-01 · Empresa', {'fields': ('company_name', 'legal_name', 'short_description')}),
        ('CG-02 · Identidad visual', {'fields': (
            ('logo', 'logo_preview'), ('logo_white', 'logo_white_preview'),
            ('isotype', 'isotype_preview'), 'favicon',
        )}),
        ('CG-03 · Contacto general y botón flotante', {'fields': (
            'phone', 'main_email', 'whatsapp_enabled', 'whatsapp_number', 'whatsapp_message',
        ), 'description': 'Los departamentos de CO-02 y sus responsables se administran en Equipo de trabajo → Departamentos. El botón flotante conserva el número general.'}),
        ('CG-04 · Dirección y horarios', {'fields': (
            'address', ('city', 'province'), 'country', 'business_hours',
            'google_maps_url', 'google_maps_embed_url',
        )}),
        ('CG-05 · Información legal y SEO', {'fields': (
            'copyright_text', 'default_seo_title', 'default_seo_description',
        )}),
        ('CG-SMTP-01 · Envíos de contacto', {'fields': (
            'contact_email_enabled', 'contact_sender_name', 'contact_smtp_sender',
            'contact_recipient_email', 'contact_extra_recipients', 'contact_subject_prefix',
        ), 'description': 'El remitente autenticado se configura en el servidor. Los destinatarios se aplicarán al nuevo servicio de envío del formulario.'}),
        ('Registro', {'classes': ('collapse',), 'fields': ('created_at', 'updated_at')}),
    )

    @admin.display(description='Correo remitente (servidor)')
    def contact_smtp_sender(self, obj):
        return settings.DEFAULT_FROM_EMAIL

    @staticmethod
    def _image(image):
        if not image:
            return 'Sin imagen cargada'
        try:
            return format_html(
                '<img src="{}" style="max-height:68px;max-width:250px;object-fit:contain;" alt="Vista previa">',
                image.url
            )
        except (AttributeError, ValueError):
            return 'Sin imagen cargada'

    @admin.display(description='Vista previa · logo')
    def logo_preview(self, obj):
        return self._image(obj.logo) if obj else '—'

    @admin.display(description='Vista previa · logo claro')
    def logo_white_preview(self, obj):
        return self._image(obj.logo_white) if obj else '—'

    @admin.display(description='Vista previa · isotipo')
    def isotype_preview(self, obj):
        return self._image(obj.isotype) if obj else '—'




# CG-06 | Correos corporativos
@admin.register(CorporateEmail)
class CorporateEmailAdmin(admin.ModelAdmin):
    list_display = ('label', 'email', 'email_type', 'order', 'is_active')
    list_display_links = ('label', 'email')
    list_editable = ('order', 'is_active')
    list_filter = ('email_type', 'is_active')
    search_fields = ('label', 'email')
    ordering = ('order', 'pk')
    fieldsets = (
        ('Correo corporativo', {'fields': ('label', 'email', 'email_type')}),
        ('Publicación', {'fields': ('order', 'is_active')}),
    )


# CG-07 | Redes sociales
@admin.register(SocialNetwork)
class SocialNetworkAdmin(admin.ModelAdmin):
    list_display = ('name', 'icon_class', 'order', 'is_active')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name', 'icon_class', 'url')
    ordering = ('order', 'pk')
    fieldsets = (
        ('Red social', {'fields': ('name', 'icon_class', 'url')}),
        ('Publicación', {'fields': ('order', 'is_active')}),
    )


# CG-08 | Llamados a la acción
@admin.register(CallToAction)
class CallToActionAdmin(admin.ModelAdmin):
    list_display = ('code', 'title', 'button_text', 'is_active')
    list_display_links = ('code', 'title')
    list_editable = ('is_active',)
    list_filter = ('is_active',)
    search_fields = ('code', 'title', 'text', 'button_text')
    fieldsets = (
        ('CTA', {'fields': ('code', 'title', 'text', 'button_text', 'button_url', 'image')}),
        ('Publicación', {'fields': ('is_active',)}),
    )
