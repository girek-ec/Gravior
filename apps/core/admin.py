from django.contrib import admin
from django.conf import settings
from django.contrib.staticfiles import finders
from django.contrib.staticfiles.storage import staticfiles_storage
from django.utils.html import format_html

from apps.core.admin_utils import SingletonAdminMixin
from .models import SiteConfiguration, CorporateEmail, SocialNetwork, CallToAction


# CG-01 | Configuración general y WhatsApp corporativo
@admin.register(SiteConfiguration)
class SiteConfigurationAdmin(SingletonAdminMixin, admin.ModelAdmin):
    list_display = ('company_name', 'phone', 'whatsapp_number', 'whatsapp_sales_number', 'main_email')
    search_fields = ('company_name', 'legal_name', 'phone', 'main_email')
    readonly_fields = ('created_at', 'updated_at', 'logo_preview', 'logo_white_preview', 'isotype_preview', 'whatsapp_general_preview', 'whatsapp_sales_preview',
                       'whatsapp_administration_preview', 'whatsapp_logistics_preview', 'whatsapp_distribution_preview', 'contact_smtp_sender')
    fieldsets = (
        ('CG-01 · Empresa', {'fields': ('company_name', 'legal_name', 'short_description')}),
        ('CG-02 · Identidad visual', {'fields': (
            ('logo', 'logo_preview'), ('logo_white', 'logo_white_preview'),
            ('isotype', 'isotype_preview'), 'favicon',
        )}),
        ('CG-03 · Contacto general y botón flotante', {'fields': (
            'phone', 'contact_informacion_show_phone', 'main_email', 'whatsapp_enabled', 'whatsapp_number', 'contact_informacion_show_whatsapp', 'whatsapp_message', ('whatsapp_general_image', 'whatsapp_general_preview'),
            'contact_informacion_heading', 'contact_informacion_description', 'contact_informacion_enabled',
        ), 'description': 'El botón flotante sigue usando WhatsApp general. Los dos interruptores CO-02 controlan solo los botones de Información general. El interruptor WhatsApp global también afecta los enlaces existentes.'}),
        ('CG-WA-01 · WhatsApp Ventas', {'fields': (
            'contact_ventas_phone', 'contact_ventas_show_phone', 'whatsapp_sales_number', 'contact_ventas_show_whatsapp', 'whatsapp_sales_message', ('whatsapp_sales_image', 'whatsapp_sales_preview'),
            'contact_ventas_heading', 'contact_ventas_description', 'contact_ventas_enabled',
        ), 'description': 'Los botones de Productos usan este número. Variables: {producto}, {linea}, {referencia}, {seccion}.'}),
        ('CG-WA-02 · WhatsApp Administración', {'fields': (
            'contact_administracion_phone', 'contact_administracion_show_phone', 'whatsapp_administration_number', 'contact_administracion_show_whatsapp', 'whatsapp_administration_message', ('whatsapp_administration_image', 'whatsapp_administration_preview'),
            'contact_administracion_heading', 'contact_administracion_description', 'contact_administracion_enabled',
        ), 'description': 'Para consultas de pagos, documentos y facturación. Variable: {seccion}.'}),
        ('CG-WA-03 · WhatsApp Logística', {'fields': (
            'contact_logistica_phone', 'contact_logistica_show_phone', 'whatsapp_logistics_number', 'contact_logistica_show_whatsapp', 'whatsapp_logistics_message', ('whatsapp_logistics_image', 'whatsapp_logistics_preview'),
            'contact_logistica_heading', 'contact_logistica_description', 'contact_logistica_enabled',
        ), 'description': 'Para coordinación, pedidos y transporte. Variable: {seccion}.'}),
        ('CG-WA-04 · WhatsApp Distribución', {'fields': (
            'contact_distribucion_phone', 'contact_distribucion_show_phone', 'whatsapp_distribution_number', 'contact_distribucion_show_whatsapp', 'whatsapp_distribution_message', ('whatsapp_distribution_image', 'whatsapp_distribution_preview'),
            'contact_distribucion_heading', 'contact_distribucion_description', 'contact_distribucion_enabled',
        ), 'description': 'Para entregas, rutas y recepción. Variable: {seccion}.'}),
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


    # CG-WA | Cada miniatura MEDIA y STATIC en horizontal (se muestran ambas).
    @staticmethod
    def _preview_whatsapp(image):
        try:
            media_url = image.url if image else ''
        except (ValueError, AttributeError, OSError):
            media_url = ''
        static_path = 'gravior/contact/contacto.webp'
        static_url = staticfiles_storage.url(static_path) if finders.find(static_path) else ''
        tiles = []
        for title, url, filename in (
            ('MEDIA · Cargada', media_url, image.name if media_url else 'Sin imagen cargada'),
            ('STATIC · Respaldo', static_url, static_path),
        ):
            preview = format_html('<img src="{}" alt="{}" loading="lazy" style="width:160px;height:95px;object-fit:contain;">', url, title) if url else 'Sin imagen'
            tiles.append(format_html('<div style="width:160px;flex:0 0 160px;min-width:160px;">'
                '<strong style="font-size:11px;">{}</strong>'
                '<div style="display:flex;justify-content:center;align-items:center;border:1px solid #ddd;min-height:95px;border-radius:5px;">{}</div>'
                '<div style="font-size:10px;overflow-wrap:anywhere;">{}</div></div>',title,preview,filename))
        return format_html('<div style="display:flex;flex-direction:row;flex-wrap:nowrap;gap:12px;max-width:100%;overflow-x:auto;">{}{}</div>', *tiles)

    @admin.display(description='Información general · MEDIA / STATIC')
    def whatsapp_general_preview(self, obj):
        return self._preview_whatsapp(obj.whatsapp_general_image) if obj else '—'

    @admin.display(description='Ventas · MEDIA / STATIC')
    def whatsapp_sales_preview(self, obj):
        return self._preview_whatsapp(obj.whatsapp_sales_image) if obj else '—'

    @admin.display(description='Administración · MEDIA / STATIC')
    def whatsapp_administration_preview(self, obj):
        return self._preview_whatsapp(obj.whatsapp_administration_image) if obj else '—'

    @admin.display(description='Logística · MEDIA / STATIC')
    def whatsapp_logistics_preview(self, obj):
        return self._preview_whatsapp(obj.whatsapp_logistics_image) if obj else '—'

    @admin.display(description='Distribución · MEDIA / STATIC')
    def whatsapp_distribution_preview(self, obj):
        return self._preview_whatsapp(obj.whatsapp_distribution_image) if obj else '—'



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
