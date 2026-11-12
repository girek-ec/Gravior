from django.contrib import admin
from django.templatetags.static import static
from django.utils.html import format_html
from apps.core.admin_utils import SingletonAdminMixin, image_preview
from .models import GeneticDocument, GeneticFeature, GeneticLine, GeneticsPage, GeneticTechnicalItem, GeneticTechnicalSection

def preview_with_fallback(image, fallback, height=80):
    url = image.url if image else static(fallback)
    return format_html('<img src="{}" style="max-height:{}px;max-width:260px;border-radius:4px;" alt="">', url, height)

@admin.register(GeneticsPage)
class GeneticsPageAdmin(SingletonAdminMixin, admin.ModelAdmin):
    readonly_fields = ('hero_preview', 'intro_icon_preview', 'intro_image_preview', 'technical_decoration_preview', 'line_decoration_preview', 'created_at', 'updated_at')
    # GRAVIOR_FASE7_GENETICA: grupos exactamente en orden de la página pública.
    fieldsets = (
        ('GE-01 · Cabecera', {'fields': ('page_title', 'headline', ('hero_image', 'hero_preview'))}),
        ('GE-02 · Introducción e indicadores', {'fields': (
            ('intro_icon', 'intro_icon_preview'), 'intro_text', 'intro_highlight',
            ('intro_image', 'intro_image_preview'),
            'counter_documents_label', 'counter_sections_label',
        ), 'description': 'Los dos números se calculan desde documentos activos y pestañas técnicas activas; no se escriben manualmente.'}),
        ('GE-03 · Pestañas y fichas técnicas', {'fields': (
            ('technical_decoration_image', 'technical_decoration_preview'),
        ), 'description': 'Las pestañas, las fichas y los PDF se editan desde sus modelos de Genética; aquí solo se sustituye la decoración opcional.'}),
        ('GE-04 · Línea genética destacada', {'fields': (
            'line_section_label', 'line_section_title',
            ('line_primary_button_text', 'line_primary_button_url'),
            ('line_secondary_button_text', 'line_secondary_button_url'),
            ('line_support_value', 'line_support_text'),
            ('line_decoration_image', 'line_decoration_preview'),
        ), 'description': 'Fotografía principal, descripción y logo se toman de la PRIMERA línea genética activa y destacada según el orden.'}),
        ('GE-05 · Características', {'fields': ('features_section_title', 'features_section_description'),
            'description': 'Las tarjetas se editan en Características genéticas, asociadas a la línea destacada.'}),
        ('GE-06 · CTA final', {'fields': ('cta_badge', 'cta_prefix', 'cta_highlight', 'cta_suffix', 'cta_url')}),
        ('SEO', {'classes': ('collapse',), 'fields': ('seo_title', 'seo_description')}),
        ('Registro', {'classes': ('collapse',), 'fields': ('created_at', 'updated_at')}),
    )
    @admin.display(description='vista previa cabecera')
    def hero_preview(self, obj):
        return preview_with_fallback(obj.hero_image if obj else None, 'crafto/gravior/genetics/genetics-hero.webp', 90)
    @admin.display(description='vista previa icono')
    def intro_icon_preview(self, obj):
        return preview_with_fallback(obj.intro_icon if obj else None, 'crafto/gravior/genetics/genetics-intro-icon.webp', 40)
    @admin.display(description='vista previa imagen')
    def intro_image_preview(self, obj):
        return preview_with_fallback(obj.intro_image if obj else None, 'crafto/gravior/genetics/genetics-intro-main.webp', 90)

    @admin.display(description='GE-03 · Vista previa decorativa')
    def technical_decoration_preview(self, obj):
        return preview_with_fallback(obj.technical_decoration_image if obj else None, 'crafto/gravior/genetics/genetics-decoration.webp', 75)

    @admin.display(description='GE-04 · Vista previa decorativa')
    def line_decoration_preview(self, obj):
        return preview_with_fallback(obj.line_decoration_image if obj else None, 'crafto/gravior/genetics/genetics-decoration.webp', 75)

class GeneticFeatureInline(admin.TabularInline):
    model = GeneticFeature
    extra = 0
    fields = ('title', 'description', 'icon_class', 'order', 'is_active')

class GeneticDocumentInline(admin.TabularInline):
    model = GeneticDocument
    extra = 0
    fields = ('title', 'document_type', 'file', 'order', 'is_active')

@admin.register(GeneticLine)
class GeneticLineAdmin(admin.ModelAdmin):
    list_display = ('image_preview', 'name', 'brand_name', 'is_featured', 'order', 'is_active')
    list_display_links = ('image_preview', 'name')
    list_editable = ('is_featured', 'order', 'is_active')
    list_filter = ('is_active', 'is_featured', 'brand_name')
    search_fields = ('name', 'brand_name', 'summary', 'description')
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ('image_preview', 'secondary_preview', 'brand_logo_preview', 'created_at', 'updated_at')
    inlines = (GeneticFeatureInline, GeneticDocumentInline)
    fieldsets = (
        ('GE-04 · Línea genética', {'fields': ('name', 'slug', 'summary', 'description', 'application')}),
        ('GE-04 · Marca', {'fields': ('brand_name', ('brand_logo', 'brand_logo_preview'))}),
        ('GE-04/05 · Imágenes', {'fields': (('main_image', 'image_preview'), ('secondary_image', 'secondary_preview'))}),
        ('04 · Publicación', {'fields': ('is_featured', 'order', 'is_active')}),
        ('05 · SEO', {'classes': ('collapse',), 'fields': ('seo_title', 'seo_description')}),
        ('Registro', {'classes': ('collapse',), 'fields': ('created_at', 'updated_at')}),
    )
    @admin.display(description='imagen actual')
    def image_preview(self, obj):
        return preview_with_fallback(obj.main_image if obj else None, 'crafto/gravior/genetics/genetics-line-main.webp', 70)
    @admin.display(description='imagen secundaria')
    def secondary_preview(self, obj):
        return preview_with_fallback(obj.secondary_image if obj else None, 'crafto/gravior/genetics/genetics-feature-default.webp', 80)
    @admin.display(description='logo actual')
    def brand_logo_preview(self, obj):
        if not obj or not obj.brand_logo:
            return 'Sin logo cargado'
        return image_preview(obj.brand_logo, height=40)

@admin.register(GeneticFeature)
class GeneticFeatureAdmin(admin.ModelAdmin):
    list_display = ('feature_preview', 'title', 'genetic_line', 'order', 'is_active')
    list_display_links = ('feature_preview', 'title')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active', 'genetic_line')
    search_fields = ('title', 'description')
    list_select_related = ('genetic_line',)
    readonly_fields = ('feature_preview_large', 'icon_preview', 'created_at', 'updated_at')
    fieldsets = (
        ('GE-05 · Contenido de tarjeta', {'fields': ('genetic_line', 'title', 'description')}),
        ('GE-05 · Diseño del banner', {'fields': (('image', 'feature_preview_large'), ('icon_image', 'icon_preview'), 'icon_class')}),
        ('03 · Enlace', {'fields': ('link_url',)}),
        ('04 · Publicación', {'fields': ('order', 'is_active')}),
        ('Registro', {'classes': ('collapse',), 'fields': ('created_at', 'updated_at')}),
    )
    @admin.display(description='imagen')
    def feature_preview(self, obj):
        image = obj.image if obj and obj.image else (obj.genetic_line.secondary_image if obj and obj.genetic_line.secondary_image else None)
        return preview_with_fallback(image, 'crafto/gravior/genetics/genetics-feature-default.webp', 55)
    @admin.display(description='vista previa banner')
    def feature_preview_large(self, obj):
        image = obj.image if obj and obj.image else (obj.genetic_line.secondary_image if obj and obj.genetic_line.secondary_image else None)
        return preview_with_fallback(image, 'crafto/gravior/genetics/genetics-feature-default.webp', 100)
    @admin.display(description='vista previa icono')
    def icon_preview(self, obj):
        return preview_with_fallback(obj.icon_image if obj else None, 'crafto/gravior/genetics/genetics-feature-icon-default.webp', 60)

@admin.register(GeneticDocument)
class GeneticDocumentAdmin(admin.ModelAdmin):
    list_display = ('title', 'genetic_line', 'document_type', 'file', 'order', 'is_active')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active', 'document_type', 'genetic_line')
    search_fields = ('title',)
    list_select_related = ('genetic_line',)

class GeneticTechnicalItemInline(admin.StackedInline):
    model = GeneticTechnicalItem
    extra = 0
    fields = (('label', 'title'), ('badge_text', 'source_name', 'source_role'), 'description', ('image', 'document'), ('order', 'is_active'))
    show_change_link = True

@admin.register(GeneticTechnicalSection)
class GeneticTechnicalSectionAdmin(admin.ModelAdmin):
    list_display = ('title', 'genetic_line', 'order', 'is_active')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active', 'genetic_line')
    search_fields = ('title',)
    prepopulated_fields = {'slug': ('title',)}
    inlines = (GeneticTechnicalItemInline,)

@admin.register(GeneticTechnicalItem)
class GeneticTechnicalItemAdmin(admin.ModelAdmin):
    list_display = ('title', 'section', 'label', 'document', 'order', 'is_active')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active', 'section')
    search_fields = ('title', 'description', 'source_name', 'source_role')
    list_select_related = ('section', 'document')
    readonly_fields = ('item_preview', 'created_at', 'updated_at')
    fieldsets = (
        ('GE-03 · Pestaña y título', {'fields': ('section', ('label', 'title'))}),
        ('GE-03 · Ficha visual', {'fields': (('badge_text', 'source_name', 'source_role'), ('image', 'item_preview'))}),
        ('03 · Contenido', {'fields': ('description', 'document')}),
        ('04 · Publicación', {'fields': ('order', 'is_active')}),
        ('Registro', {'classes': ('collapse',), 'fields': ('created_at', 'updated_at')}),
    )
    @admin.display(description='vista previa')
    def item_preview(self, obj):
        return preview_with_fallback(obj.image if obj else None, 'crafto/gravior/genetics/genetics-item-default.webp', 70)
