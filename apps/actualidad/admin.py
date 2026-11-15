from django.contrib import admin
from django.utils.html import format_html

from apps.core.admin_utils import image_preview

from .models import Post, PostCategory, PDFDocument


@admin.register(PostCategory)
class PostCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'order', 'is_active')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('image_preview', 'title', 'category', 'published_at', 'is_published', 'is_featured')
    list_display_links = ('image_preview', 'title')
    list_editable = ('is_published', 'is_featured')
    list_filter = ('is_published', 'is_featured', 'category')
    search_fields = ('title', 'excerpt', 'content', 'author')
    date_hierarchy = 'published_at'
    list_select_related = ('category',)
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ('image_preview', 'thumbnail_preview', 'created_at', 'updated_at')
    fieldsets = (
        ('Publicación', {'fields': ('category', 'title', 'slug', 'excerpt', 'content', 'author')}),
        ('Imágenes', {'fields': (('main_image', 'image_preview'), ('thumbnail', 'thumbnail_preview'))}),
        ('Estado', {'fields': ('published_at', 'is_published', 'is_featured')}),
        ('SEO', {'classes': ('collapse',), 'fields': ('seo_title', 'seo_description')}),
        ('Registro', {'classes': ('collapse',), 'fields': ('created_at', 'updated_at')}),
    )

    @admin.display(description='imagen')
    def image_preview(self, obj):
        return image_preview(obj.main_image, height=50)

    @admin.display(description='vista previa')
    def thumbnail_preview(self, obj):
        return image_preview(obj.thumbnail, height=50)



# DOCUMENTOS PDF | Carrusel de portada + título + archivo
@admin.register(PDFDocument)
class PDFDocumentAdmin(admin.ModelAdmin):
    list_display = ('cover_preview', 'title', 'pdf_link', 'order', 'is_active')
    list_display_links = ('cover_preview', 'title')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('title',)
    readonly_fields = ('cover_preview_large', 'pdf_link', 'created_at', 'updated_at')
    fieldsets = (
        ('Documento PDF', {'fields': ('title', 'cover_image', 'cover_preview_large', 'pdf_file', 'pdf_link')}),
        ('Visualización y orden', {'fields': ('order', 'is_active')}),
        ('Registro', {'classes': ('collapse',), 'fields': ('created_at', 'updated_at')}),
    )

    @admin.display(description='Portada')
    def cover_preview(self, obj):
        if not obj or not obj.cover_image:
            return 'Sin portada'
        return format_html(
            '<img src="{}" alt="Portada" style="width:55px;height:68px;object-fit:contain;border-radius:4px;">',
            obj.cover_image.url,
        )

    @admin.display(description='Vista previa de portada')
    def cover_preview_large(self, obj):
        if not obj or not obj.cover_image:
            return 'Selecciona una imagen y guarda para visualizarla.'
        return format_html(
            '<img src="{}" alt="Portada" style="width:115px;height:145px;object-fit:contain;border-radius:6px;">',
            obj.cover_image.url,
        )

    @admin.display(description='PDF')
    def pdf_link(self, obj):
        if not obj or not obj.pdf_file:
            return 'Guarda el documento para obtener el enlace.'
        return format_html(
            '<a href="{}" target="_blank" rel="noopener noreferrer">Ver PDF</a>',
            obj.pdf_file.url,
        )

from . import admin_page  # GRAVIOR_ACTUALIDAD_ADMIN_WEBP_V1
