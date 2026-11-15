from apps.core.seo_fields import PageSEOFields
from django.db import models
from django.core.validators import FileExtensionValidator
from django.db.models.signals import post_delete
from django.dispatch import receiver
from django.utils import timezone

from apps.core.models import SlugFromNameMixin, TimeStampedModel
from .image_processing import PostImageMixin, schedule_unused_post_image_delete


class PostCategory(SlugFromNameMixin, TimeStampedModel):
    name = models.CharField('categoría', max_length=60)
    slug = models.SlugField('identificador', max_length=80, unique=True, blank=True,
                            help_text='Se genera automáticamente desde el nombre. Se usa en el filtro de Actualidad.')
    order = models.PositiveIntegerField('orden', default=0)
    is_active = models.BooleanField('activo', default=True)

    class Meta:
        verbose_name = 'categoría de publicaciones'
        verbose_name_plural = 'categorías'
        ordering = ['order', 'pk']

    def __str__(self):
        return self.name


class PublishedPostQuerySet(models.QuerySet):
    def published(self):
        """Publicadas, con fecha ya cumplida y categoría activa."""
        return self.filter(is_published=True, published_at__lte=timezone.now(), category__is_active=True)


class Post(PageSEOFields, PostImageMixin, SlugFromNameMixin, TimeStampedModel):
    IMAGE_FIELDS = ('main_image', 'thumbnail')
    slug_source = 'title'

    # PROTECT: no se borra una categoría que tiene publicaciones (sección 21.3).
    category = models.ForeignKey(PostCategory, on_delete=models.PROTECT, related_name='posts',
                                 verbose_name='categoría')
    title = models.CharField('título', max_length=160)
    slug = models.SlugField('identificador para URL', max_length=180, unique=True, blank=True,
                            help_text='Se genera automáticamente desde el título. Es parte de la URL: /actualidad/<identificador>/.')
    excerpt = models.TextField('resumen', max_length=300, help_text='Texto breve para las tarjetas y la cita del artículo.')
    content = models.TextField(
        'contenido',
        help_text='Texto plano. Separa los párrafos con una línea en blanco. No se interpreta HTML: se muestra tal cual.')
    main_image = models.ImageField('imagen principal', upload_to='blog/', blank=True, help_text='Opcional. Se almacena solo WebP optimizado; si se deja vacío se usa static.')
    thumbnail = models.ImageField('miniatura', upload_to='blog/thumbnails/', blank=True, help_text='Opcional. Se almacena WebP; si está vacía se usa la imagen principal o static.')
    author = models.CharField('autor', max_length=120, blank=True, help_text='Solo si se publica.')
    published_at = models.DateTimeField('fecha de publicación', default=timezone.now,
                                        help_text='Una fecha futura deja la publicación programada (no visible hasta entonces).')
    is_featured = models.BooleanField('destacar en Inicio', default=False,
                                      help_text='Reservado para una sección de actualidad en el inicio (la maqueta actual no la tiene).')
    is_published = models.BooleanField('publicado', default=True)
    seo_title = models.CharField('título SEO', max_length=70, blank=True,
                                 help_text='Si se deja vacío se usa el título.')
    seo_description = models.TextField('descripción SEO', max_length=300, blank=True,
                                       help_text='Si se deja vacía se usa el resumen.')

    objects = PublishedPostQuerySet.as_manager()

    class Meta:
        verbose_name = 'publicación'
        verbose_name_plural = 'noticias y artículos'
        ordering = ['-published_at', '-pk']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('actualidad:detail', kwargs={'slug': self.slug})

    @property
    def card_image(self):
        return self.thumbnail or self.main_image

    @property
    def paragraphs(self):
        """Párrafos del contenido (separados por líneas en blanco)."""
        blocks = [block.strip() for block in self.content.replace('\r\n', '\n').split('\n\n')]
        return [block for block in blocks if block]



# DOCUMENTOS PDF | Colección independiente de las noticias.
class PDFDocument(PostImageMixin, TimeStampedModel):
    """Título, portada y PDF visibles en el carrusel de Actualidad."""
    IMAGE_FIELDS = ('cover_image',)

    title = models.CharField('título del documento', max_length=160)
    cover_image = models.ImageField(
        'imagen de portada', upload_to='blog/documents/covers/',
        help_text='Portada que se muestra en el carrusel. Se procesa con PostImageMixin.'
    )
    pdf_file = models.FileField(
        'archivo PDF', upload_to='blog/documents/pdfs/',
        validators=[FileExtensionValidator(allowed_extensions=['pdf'])],
        help_text='Archivo .pdf que se abrirá al hacer clic en Ver PDF.'
    )
    order = models.PositiveIntegerField('orden de aparición', default=0)
    is_active = models.BooleanField('visible en la web', default=True)

    class Meta:
        verbose_name = 'documento PDF'
        verbose_name_plural = 'documentos PDF'
        ordering = ['order', 'pk']

    def __str__(self):
        return self.title


class NewsPage(PageSEOFields, PostImageMixin, TimeStampedModel):
    """Contenido administrable de Actualidad, secciones AC-01, AC-02 y AC-03."""
    IMAGE_FIELDS = ('hero_image', 'decoration_image', 'intro_image', 'proof_image')
    # AC-01 | Cabecera
    page_title = models.CharField('01 · Etiqueta portada', max_length=100, blank=True, default='Actualidad')
    hero_heading = models.CharField('01 · Título principal', max_length=220, blank=True, default='Noticias, novedades y conocimiento del sector')
    hero_image = models.ImageField('01 · Fotografía de portada', upload_to='blog/page/', blank=True)
    # AC-02 | Introducción
    decoration_image = models.ImageField('02 · Decoración lateral', upload_to='blog/page/', blank=True)
    intro_image = models.ImageField('02 · Fotografía de presentación', upload_to='blog/page/', blank=True)
    intro_eyebrow = models.CharField('02 · Etiqueta superior', max_length=100, blank=True, default='Actualidad GRAVIOR')
    intro_heading = models.CharField('02 · Título principal', max_length=220, blank=True, default='Información para mantenernos conectados con el sector avícola')
    intro_description = models.TextField('02 · Descripción', blank=True, default='Compartimos novedades, conocimiento técnico y noticias relevantes para el sector avícola.')
    primary_button_text = models.CharField('02 · Texto del botón principal', max_length=80, blank=True, default='Ver publicaciones')
    primary_button_url = models.CharField('02 · Enlace del botón principal', max_length=500, blank=True, default='#gravior-actualidad-03')
    secondary_button_text = models.CharField('02 · Texto del segundo botón', max_length=80, blank=True, default='Contactarnos')
    secondary_button_url = models.CharField('02 · Enlace del segundo botón', max_length=500, blank=True, default='/contacto/')
    proof_image = models.ImageField('02 · Imagen del respaldo', upload_to='blog/page/', blank=True)
    proof_highlight = models.CharField('02 · Frase destacada', max_length=100, blank=True, default='GRAVIOR')
    proof_caption = models.CharField('02 · Frase complementaria', max_length=220, blank=True, default='Información y conocimiento al servicio del sector avícola.')
    # AC-03 | Listado
    cards_heading = models.CharField('03 · Título de las noticias', max_length=160, blank=True, default='Actualidad')
    cards_description = models.CharField('03 · Descripción del listado', max_length=260, blank=True, default='Novedades corporativas, artículos técnicos y noticias del sector.')
    class Meta:
        verbose_name = 'contenido de la página Actualidad'
        verbose_name_plural = 'contenido de la página Actualidad'
    def __str__(self):
        return 'Actualidad · Contenido por secciones'
    @classmethod
    def get_current(cls):
        obj = cls.objects.order_by('pk').first()
        if obj is None:
            obj, _ = cls.objects.get_or_create(pk=1)
        return obj


@receiver(post_delete, sender=Post)
@receiver(post_delete, sender=NewsPage)
@receiver(post_delete, sender=PDFDocument)
def delete_news_images_on_delete(sender, instance, **kwargs):
    for field_name in instance.IMAGE_FIELDS:
        f = getattr(instance, field_name)
        if f and f.name:
            schedule_unused_post_image_delete(f.name, sender._meta.get_field(field_name).storage)
# GRAVIOR_ACTUALIDAD_MODELS_WEBP_V1
