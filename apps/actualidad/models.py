from apps.core.seo_fields import PageSEOFields
from django.db import models
from django.core.validators import FileExtensionValidator, MinValueValidator, MaxValueValidator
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
    IMAGE_FIELDS = ('main_image',)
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
    main_image = models.ImageField('fotografía única', upload_to='blog/', blank=True, help_text='Una sola imagen WebP optimizada para tarjeta y artículo. Ajusta ambos encuadres abajo; si está vacía se usa STATIC.')
    card_focus_x = models.PositiveSmallIntegerField('Tarjeta cuadrada · posición horizontal (%)', default=50, validators=[MinValueValidator(0), MaxValueValidator(100)])
    card_focus_y = models.PositiveSmallIntegerField('Tarjeta cuadrada · posición vertical (%)', default=50, validators=[MinValueValidator(0), MaxValueValidator(100)])
    card_zoom = models.PositiveSmallIntegerField('Tarjeta cuadrada · zoom (%)', default=100, validators=[MinValueValidator(100), MaxValueValidator(200)])
    detail_focus_x = models.PositiveSmallIntegerField('Publicación panorámica · posición horizontal (%)', default=50, validators=[MinValueValidator(0), MaxValueValidator(100)])
    detail_focus_y = models.PositiveSmallIntegerField('Publicación panorámica · posición vertical (%)', default=50, validators=[MinValueValidator(0), MaxValueValidator(100)])
    detail_zoom = models.PositiveSmallIntegerField('Publicación panorámica · zoom (%)', default=100, validators=[MinValueValidator(100), MaxValueValidator(200)])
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

    def _crop_style(self, prefix):
        # Posición y zoom numéricos, con límites defensivos para datos importados.
        x = max(0, min(100, getattr(self, prefix + '_focus_x')))
        y = max(0, min(100, getattr(self, prefix + '_focus_y')))
        zoom = max(100, min(200, getattr(self, prefix + '_zoom')))
        if not self.main_image:
            x, y, zoom = 50, 50, 100
        return f'object-position:{x}% {y}%;transform-origin:{x}% {y}%;transform:scale({zoom / 100:.2f});'

    @property
    def card_crop_style(self):
        return self._crop_style('card')

    @property
    def detail_crop_style(self):
        return self._crop_style('detail')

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
    IMAGE_FIELDS = ('hero_image',)
    # AC-01 | Cabecera
    page_title = models.CharField('01 · Etiqueta portada', max_length=100, blank=True, default='Actualidad')
    hero_heading = models.CharField('01 · Título principal', max_length=220, blank=True, default='Noticias, novedades y conocimiento del sector')
    hero_image = models.ImageField('01 · Fotografía de portada', upload_to='blog/page/', blank=True)
    # AC-02 | Biblioteca documental
    documents_heading = models.CharField('02 · Título de la biblioteca documental', max_length=160, default='Biblioteca documental')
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
