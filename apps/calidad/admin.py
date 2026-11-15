from django.contrib import admin

from apps.core.admin_utils import SingletonAdminMixin, image_preview

from .models import QualityArea, QualityPage, QualityStep


@admin.register(QualityPage)
class QualityPageAdmin(SingletonAdminMixin, admin.ModelAdmin):
    readonly_fields = (
        'main_preview', 'intro_preview', 'decoration_preview', 'proof_preview', 'created_at', 'updated_at'
    )
    fieldsets = (
        ('CA-01 · Portada (960 × 489)', {
            'fields': ('page_title', 'intro', ('main_image', 'main_preview')),
        }),
        ('CA-02 · Nuestro compromiso (578 × 691)', {
            'fields': ('intro_eyebrow', 'intro_heading', ('intro_image', 'intro_preview'), 'description'),
        }),
        ('CA-02 · Botones', {
            'fields': (('cta_text', 'cta_url'), ('secondary_cta_text', 'secondary_cta_url')),
        }),
        ('CA-02 · Franja inferior de respaldo (197 × 87)', {
            'fields': (('proof_image', 'proof_preview'), 'proof_highlight', 'proof_caption'),
        }),
        ('CA-03 · Encabezado de áreas', {
            'fields': ('cards_heading', 'cards_description'),
        }),
        ('CA-02 · Imagen decorativa lateral (110 × 297)', {
            'classes': ('collapse',), 'fields': (('decoration_image', 'decoration_preview'),),
        }),
        ('Contenido existente · preservado', {
            'classes': ('collapse',), 'fields': ('quality_commitment', 'biosecurity_approach'),
        }),
        ('SEO', {'fields': ('seo_title', 'seo_description')}),
        ('Registro', {'classes': ('collapse',), 'fields': ('created_at', 'updated_at')}),
    )

    @admin.display(description='vista previa · cabecera')
    def main_preview(self, obj):
        return image_preview(obj.main_image, height=70)

    @admin.display(description='vista previa · presentación')
    def intro_preview(self, obj):
        return image_preview(obj.intro_image, height=85)

    @admin.display(description='vista previa · decoración')
    def decoration_preview(self, obj):
        return image_preview(obj.decoration_image, height=75)

    @admin.display(description='vista previa · respaldo')
    def proof_preview(self, obj):
        return image_preview(obj.proof_image, height=50)


class QualityStepInline(admin.TabularInline):
    model = QualityStep
    extra = 0
    fields = ('number', 'title', 'description', 'order', 'is_active')


@admin.register(QualityArea)
class QualityAreaAdmin(admin.ModelAdmin):
    list_display = ('image_preview', 'icon_preview', 'name', 'icon_class', 'order', 'is_active')
    list_display_links = ('image_preview', 'name')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name', 'description', 'card_description')
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ('image_preview', 'icon_preview')
    fieldsets = (
        ('CA-03 · Tarjeta de área', {
            'fields': ('name', 'slug', 'description', 'card_description', 'link_url'),
        }),
        ('CA-03 · Fotografía e icono', {
            'fields': (('image', 'image_preview'), ('icon_image', 'icon_preview'), 'icon_class'),
        }),
        ('Publicación y orden', {'fields': ('order', 'is_active')}),
    )
    inlines = (QualityStepInline,)

    @admin.display(description='foto')
    def image_preview(self, obj):
        return image_preview(obj.image, height=50)

    @admin.display(description='icono')
    def icon_preview(self, obj):
        return image_preview(obj.icon_image, height=45)


@admin.register(QualityStep)
class QualityStepAdmin(admin.ModelAdmin):
    list_display = ('title', 'quality_area', 'number', 'order', 'is_active')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active', 'quality_area')
    search_fields = ('title', 'description')
    list_select_related = ('quality_area',)
