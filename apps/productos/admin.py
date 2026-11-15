from django.contrib import admin
from django import forms
from apps.core.admin_utils import image_preview
from .models import Product, ProductCategory, ProductDocument, ProductFeature


# PR | Áreas de texto compactas (solo presentación del administrador)
class TextosCompactosMixin:
    filas_texto = {}
    ancho_texto = '100%'

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        campo = super().formfield_for_dbfield(db_field, request, **kwargs)
        if campo is not None and isinstance(campo.widget, forms.Textarea):
            filas = self.filas_texto.get(db_field.name, 3)
            campo.widget.attrs.update({
                'rows': filas,
                'style': (
                    f'display:block;width:100%;max-width:{self.ancho_texto};'
                    'height:auto;min-height:0;box-sizing:border-box;'
                    'resize:vertical;overflow-y:auto;'
                ),
            })
        return campo

# PR | Categorías
@admin.register(ProductCategory)
class ProductCategoryAdmin(TextosCompactosMixin, admin.ModelAdmin):
    filas_texto = {'description': 2}
    list_display = ('name', 'slug', 'order', 'is_active')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}

# PR | Características de producto
class ProductFeatureInline(TextosCompactosMixin, admin.TabularInline):
    filas_texto = {'description': 2}
    ancho_texto = '360px'
    model = ProductFeature
    extra = 0
    fields = ('title', 'description', 'order', 'is_active')

# PR | Documentación de producto
class ProductDocumentInline(admin.TabularInline):
    model = ProductDocument
    extra = 0
    fields = ('title', 'document_type', 'file', 'order', 'is_active')

# PR | Productos relacionados con Genética
@admin.register(Product)
class ProductAdmin(TextosCompactosMixin, admin.ModelAdmin):
    filas_texto = {
        'summary': 2,
        'description': 3,
        'application': 3,
        'benefits': 3,
        'seo_description': 2,
    }
    list_display = (
        'image_preview', 'name', 'category', 'genetic_line', 'logo_genetico_lista',
        'reference', 'is_featured', 'order', 'is_active',
    )
    list_display_links = ('image_preview', 'name')
    list_editable = ('is_featured', 'order', 'is_active')
    list_filter = ('is_active', 'is_featured', 'category', 'genetic_line')
    search_fields = ('name', 'brand', 'reference', 'summary', 'description', 'genetic_line__name')
    list_select_related = ('category', 'genetic_line')
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ('image_preview', 'banner_preview', 'card_side_preview', 'logo_genetico_preview')
    inlines = (ProductFeatureInline, ProductDocumentInline)
    fieldsets = (
        ('Producto', {'fields': ('category', 'genetic_line', 'name', 'slug', 'brand', 'reference', 'summary', 'description')}),
        ('PR-03 · Logotipo desde Genética', {'fields': ('logo_genetico_preview',)}),
        ('Aplicación y beneficios', {'fields': ('application', 'benefits')}),
        ('Imágenes de la maqueta', {'fields': (
            'main_image', 'image_preview',
            'banner_image', 'banner_preview',
            'card_side_image', 'card_side_preview',
        )}),
        ('Consulta y publicación', {'fields': ('inquiry_button_text', 'is_featured', 'order', 'is_active')}),
        ('SEO', {'classes': ('collapse',), 'fields': ('seo_title', 'seo_description')}),
    )

    @admin.display(description='Imagen')
    def image_preview(self, obj):
        return image_preview(obj.main_image, height=50) if obj else ''

    @admin.display(description='Cabecera')
    def banner_preview(self, obj):
        return image_preview(obj.banner_image, height=55) if obj else ''

    @admin.display(description='Franja lateral')
    def card_side_preview(self, obj):
        return image_preview(obj.card_side_image, height=80) if obj else ''

    @admin.display(description='PR-03 · Logotipo')
    def logo_genetico_lista(self, obj):
        if obj and obj.genetic_line_id and obj.genetic_line.brand_logo:
            return image_preview(obj.genetic_line.brand_logo, height=48)
        return 'Sin logo'

    @admin.display(description='PR-03 · Logotipo desde Genética [GeneticLine.brand_logo]')
    def logo_genetico_preview(self, obj):
        if obj and obj.genetic_line_id and obj.genetic_line.brand_logo:
            return image_preview(obj.genetic_line.brand_logo, height=90)
        return 'Selecciona una línea genética con su logotipo cargado.'

# PR | Características
@admin.register(ProductFeature)
class ProductFeatureAdmin(TextosCompactosMixin, admin.ModelAdmin):
    filas_texto = {'description': 2}
    list_display = ('title', 'product', 'order', 'is_active')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active', 'product__category')
    search_fields = ('title', 'description', 'product__name')
    list_select_related = ('product',)

# PR | Documentos
@admin.register(ProductDocument)
class ProductDocumentAdmin(admin.ModelAdmin):
    list_display = ('title', 'product', 'document_type', 'file', 'order', 'is_active')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active', 'document_type')
    search_fields = ('title', 'product__name')
    list_select_related = ('product',)


# PR-SEO · Metadatos de la página /productos/ (no de cada tarjeta).
from .models import ProductCatalogSEO
from apps.core.admin_utils import SingletonAdminMixin

@admin.register(ProductCatalogSEO)
class ProductCatalogSEOAdmin(SingletonAdminMixin, admin.ModelAdmin):
    fieldsets = (('PR-SEO · Página Productos', {
        'fields': ('seo_title', 'seo_description', 'seo_social_title', 'seo_social_description',
                   'seo_image', 'seo_focus_x', 'seo_focus_y', 'seo_noindex'),
    }),)
