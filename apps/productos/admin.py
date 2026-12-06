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


# PR-01–03 | Contenido general y SEO de la página en una sola ficha.
from .models import ProductCatalogSEO
from apps.core.admin_utils import SingletonAdminMixin
from django.utils.html import format_html, format_html_join
from apps.core.admin_editorial_organizado import comparar_imagen

@admin.register(ProductCatalogSEO)
class ProductCatalogSEOAdmin(TextosCompactosMixin, SingletonAdminMixin, admin.ModelAdmin):
    filas_texto = {'proposal_points': 6}
    readonly_fields = ('portada_efectiva', 'propuesta_efectiva', 'created_at', 'updated_at')
    fieldsets = (
        ('PR-01 · Portada', {'fields': ('page_title', 'hero_heading', 'hero_image', 'portada_efectiva'),
         'description': 'La fotografía de esta ficha tiene prioridad. Si está vacía, se mantiene la portada del producto destacado o el respaldo STATIC.'}),
        ('PR-02 · Propuesta de productos', {'fields': ('proposal_heading', 'proposal_points', 'propuesta_efectiva'),
         'description': 'Personaliza hasta seis puntos. Vacío: mantiene las características automáticas y los textos de respaldo.'}),
        ('PR-03 · Catálogo y tarjetas', {'fields': ('all_categories_label', 'featured_label', 'inquiry_button_text'),
         'description': 'Edita las categorías, productos, características y documentos en sus administradores enlazados en la guía.'}),
        ('SEO', {'fields': ('seo_title', 'seo_description', 'seo_social_title', 'seo_social_description', 'seo_image', 'seo_focus_x', 'seo_focus_y', 'seo_noindex')}),
        ('Registro', {'classes': ('collapse',), 'fields': ('created_at', 'updated_at')}),
    )

    @staticmethod
    def _destacado():
        from .views import active_products
        return active_products().order_by('-is_featured', 'order', 'pk').first()

    @admin.display(description='Portada efectiva · catálogo sin filtro')
    def portada_efectiva(self, obj):
        product = self._destacado()
        image = (obj.hero_image if obj else None) or ((product.banner_image or product.main_image) if product else None)
        source = 'Portada general' if obj and obj.hero_image else (f'Producto: {product.name}' if image and product else 'Respaldo STATIC')
        return format_html('<div><strong>{}</strong>{}</div>', source, comparar_imagen(image, 'gravior/products/placeholder-hero.webp', 'hero_image'))

    @admin.display(description='Propuesta efectiva · catálogo sin filtro')
    def propuesta_efectiva(self, obj):
        from .views import resolve_proposal
        points = resolve_proposal(obj or ProductCatalogSEO(), self._destacado())
        return format_html('<ol>{}</ol>', format_html_join('', '<li>{}</li>', ((point,) for point in points)))
