from django.contrib import admin
from django import forms
from django.templatetags.static import static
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


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = '__all__'
        widgets = {
            prefix + '_' + suffix: forms.NumberInput(attrs={'type': 'range', 'min': low, 'max': high, 'step': 1})
            for prefix in ('card', 'detail')
            for suffix, low, high in (('focus_x', 0, 100), ('focus_y', 0, 100), ('zoom', 100, 200))
        }


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    form = PostForm

    class Media:
        css = {'all': ('gravior/admin/image-cropper.css',)}
        js = ('gravior/admin/image-cropper.js',)

    list_display = ('image_preview', 'title', 'category', 'published_at', 'is_published', 'is_featured')
    list_display_links = ('image_preview', 'title')
    list_editable = ('is_published', 'is_featured')
    list_filter = ('is_published', 'is_featured', 'category')
    search_fields = ('title', 'excerpt', 'content', 'author')
    date_hierarchy = 'published_at'
    list_select_related = ('category',)
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ('image_preview', 'crop_previews', 'created_at', 'updated_at')
    fieldsets = (
        ('Publicación', {'fields': ('category', 'title', 'slug', 'excerpt', 'content', 'author')}),
        ('AC-03 · Fotografía única', {'fields': ('main_image', 'crop_previews', 'card_focus_x', 'card_focus_y', 'card_zoom', 'detail_focus_x', 'detail_focus_y', 'detail_zoom'),
          'description': 'Una sola fotografía. Ajuste los dos encuadres independientemente y guarde. No se modifica el archivo original.'}),
        ('Estado', {'fields': ('published_at', 'is_published', 'is_featured')}),
        ('SEO', {'classes': ('collapse',), 'fields': ('seo_title', 'seo_description')}),
        ('Registro', {'classes': ('collapse',), 'fields': ('created_at', 'updated_at')}),
    )

    @admin.display(description='imagen')
    def image_preview(self, obj):
        return image_preview(obj.main_image, height=50)

    @admin.display(description='Encuadres · Tarjeta y artículo')
    def crop_previews(self, obj):
        master = obj.main_image.url if obj and obj.main_image else ''
        return format_html(
            '<div id="grv-crop-editor" data-master="{}" data-master-input="main_image" data-prefixes="card,detail" data-card-default="{}" data-detail-default="{}">'
            '<div class="grv-crop-grid">'
            '<div><strong>Actualidad · 1:1</strong><div class="grv-crop-frame grv-crop-square"><img alt="Encuadre cuadrado" data-crop="card"></div><button type="button" data-reset="card">Centrar y restablecer</button></div>'
            '<div><strong>Artículo · 16:9</strong><div class="grv-crop-frame grv-crop-panoramic"><img alt="Encuadre panorámico" data-crop="detail"></div><button type="button" data-reset="detail">Centrar y restablecer</button></div>'
            '</div><p>Los cambios se guardan con la publicación. La fotografía original se conserva.</p></div>',
            master, static('gravior/news/card-default.webp'), static('gravior/news/hero-default.webp'))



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
