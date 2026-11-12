from django.contrib import admin
from django.templatetags.static import static
from django.utils.html import format_html
from apps.core.admin_utils import SingletonAdminMixin
from .models import AboutPage, CorporateValue

def preview_with_fallback(image, fallback, height=80):
    url = image.url if image else static(fallback)
    return format_html('<img src="{}" style="max-height:{}px;max-width:240px;border-radius:4px;" alt="">', url, height)

@admin.register(AboutPage)
class AboutPageAdmin(SingletonAdminMixin, admin.ModelAdmin):
    readonly_fields = ('main_preview', 'secondary_preview', 'why_preview', 'team_banner_preview', 'created_at', 'updated_at')
    fieldsets = (
        ('01 · Cabecera', {'fields': ('page_title', 'intro', ('main_image', 'main_preview'))}),
        ('02 · Contenido corporativo compartido', {'fields': ('company_description',)}),
        ('03 · Nuestra visión', {'fields': ('vision_section_label', 'value_proposition', 'vision', ('secondary_image', 'secondary_preview'), 'solutions_button_text', 'video_button_text', 'corporate_video_url')}),
        ('04 · Propósito', {'fields': ('purpose',)}),
        ('05 · Lo que hacemos', {'fields': ('work_title', 'work_description'), 'description': 'Las tarjetas de esta sección se administran en “Lo que hacemos”.'}),
        ('06 · ¿Por qué GRAVIOR?', {'fields': ('why_label', 'why_title', 'client_commitment', ('why_image', 'why_preview'))}),
        ('07 · Equipo técnico', {'fields': ('team_title', 'team_button_text', ('team_banner_image', 'team_banner_preview'))}),
        ('08 · SEO', {'fields': ('seo_title', 'seo_description')}),
        ('Registro', {'classes': ('collapse',), 'fields': ('created_at', 'updated_at')}),
    )
    @admin.display(description='vista previa actual')
    def main_preview(self, obj):
        return preview_with_fallback(obj.main_image, 'crafto/images/gravior/about/about-main.webp', 90)
    @admin.display(description='vista previa actual')
    def secondary_preview(self, obj):
        return preview_with_fallback(obj.secondary_image, 'crafto/images/gravior/about/about-secondary.webp', 90)
    @admin.display(description='vista previa actual')
    def why_preview(self, obj):
        return preview_with_fallback(obj.why_image, 'crafto/images/gravior/about/about-why-main.webp', 110)
    @admin.display(description='vista previa actual')
    def team_banner_preview(self, obj):
        return preview_with_fallback(obj.team_banner_image, 'crafto/images/gravior/about/about-team-banner.webp', 90)

@admin.register(CorporateValue)
class CorporateValueAdmin(admin.ModelAdmin):
    list_display = ('image_preview', 'name', 'icon_class', 'order', 'is_active')
    list_display_links = ('image_preview', 'name')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name', 'description')
    readonly_fields = ('image_preview', 'created_at', 'updated_at')
    fields = ('name', 'description', 'icon_class', ('image', 'image_preview'), 'order', 'is_active', 'created_at', 'updated_at')
    @admin.display(description='imagen actual')
    def image_preview(self, obj):
        return preview_with_fallback(obj.image, 'crafto/images/gravior/about/about-value-default.webp', 60)
