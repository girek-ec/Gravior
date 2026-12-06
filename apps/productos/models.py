from apps.core.seo_fields import PageSEOFields
from django.db import models, transaction
from django.db.models import Q
from django.db.models.signals import post_delete
from django.dispatch import receiver

from apps.core.models import SlugFromNameMixin, TimeStampedModel
from apps.core.validators import pdf_validators
from .image_processing import optimize_product_upload


class ProductCategory(SlugFromNameMixin, TimeStampedModel):
    name = models.CharField('categoría', max_length=80)
    slug = models.SlugField('identificador', max_length=100, unique=True, blank=True,
                            help_text='Se genera automáticamente desde el nombre. Se usa en el filtro del catálogo.')
    description = models.TextField('descripción', max_length=300, blank=True)
    order = models.PositiveIntegerField('orden', default=0)
    is_active = models.BooleanField('activo', default=True)

    class Meta:
        verbose_name = 'categoría de productos'
        verbose_name_plural = 'categorías'
        ordering = ['order', 'pk']

    def __str__(self):
        return self.name


class Product(SlugFromNameMixin, TimeStampedModel):
    """Producto o solución del catálogo informativo: sin precio, carrito, stock ni pago."""
    # PROTECT: no se borra una categoría que tiene productos.
    category = models.ForeignKey(ProductCategory, on_delete=models.PROTECT, related_name='products',
                                 verbose_name='categoría')
    # PR-03 | Relación directa con Genética para reutilizar su logotipo.
    genetic_line = models.ForeignKey(
        'genetica.GeneticLine',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='products',
        verbose_name='línea genética',
    )
    name = models.CharField('nombre', max_length=120,
                            help_text='Se muestra en grande en la tarjeta del catálogo: preferir nombres cortos (una o dos palabras).')
    slug = models.SlugField('identificador para URL', max_length=140, unique=True, blank=True,
                            help_text='Se genera automáticamente desde el nombre. Reservado para la futura página de detalle.')
    brand = models.CharField('marca', max_length=80, blank=True,
                             help_text='Solo si aplica. Aún no se muestra en la web (no hay página de detalle).')
    reference = models.CharField('código / referencia', max_length=40, blank=True)
    summary = models.TextField('resumen', max_length=200, help_text='Texto breve para la tarjeta del catálogo.')
    description = models.TextField('descripción completa', help_text='Aún no se muestra en la web (no hay página de detalle).')
    # Las tres imágenes son opcionales. Django guarda solo la versión WebP optimizada.
    main_image = models.ImageField(
        'imagen principal', upload_to='products/', blank=True,
        help_text='Opcional. Admite JPG, PNG y WebP de cualquier peso permitido por el servidor. Se optimiza a WebP (máx. 2200 px de lado).'
    )
    banner_image = models.ImageField(
        'imagen de cabecera del catálogo', upload_to='products/banners/', blank=True,
        help_text='Opcional. Se transforma a WebP optimizado (máx. 2200 px de lado). En blanco usa la imagen principal o el respaldo estático.'
    )
    card_side_image = models.ImageField(
        'imagen decorativa lateral de la tarjeta', upload_to='products/cards/', blank=True,
        help_text='Opcional. Se transforma a WebP optimizado (máx. 1400 px de lado). En blanco utiliza la imagen estática predeterminada.'
    )
    application = models.TextField('aplicación', blank=True, help_text='Aún no se muestra en la web (no hay página de detalle).')
    benefits = models.TextField('beneficios', blank=True, help_text='Aún no se muestra en la web (no hay página de detalle).')
    inquiry_button_text = models.CharField(
        'texto del botón de consulta', max_length=40, blank=True,
        help_text='Ej.: Solicitar información. Abre WhatsApp si está activo en la configuración general; si no, Contacto.'
    )
    is_featured = models.BooleanField('destacar', default=False, help_text='Aparece en las pestañas del inicio.')
    order = models.PositiveIntegerField('orden', default=0)
    is_active = models.BooleanField('activo', default=True)
    seo_title = models.CharField('título SEO', max_length=70, blank=True)
    seo_description = models.TextField('descripción SEO', max_length=300, blank=True)

    class Meta:
        verbose_name = 'producto'
        verbose_name_plural = 'productos'
        ordering = ['order', 'pk']

    def __str__(self):
        return self.name

    # Optimización y limpieza de las tres imágenes, también fuera del Admin.
    IMAGE_FIELDS = ('main_image', 'banner_image', 'card_side_image')

    def save(self, *args, **kwargs):
        update_fields = kwargs.get('update_fields')
        saved_fields = set(update_fields) if update_fields is not None else set(self.IMAGE_FIELDS)
        old_paths = {}
        if self.pk:
            old_paths = type(self).objects.filter(pk=self.pk).values(*self.IMAGE_FIELDS).first() or {}

        for field_name in self.IMAGE_FIELDS:
            if field_name not in saved_fields:
                continue
            image = getattr(self, field_name)
            # _committed=False significa nueva subida aún no guardada en storage.
            if image and not image._committed:
                setattr(self, field_name, optimize_product_upload(image))

        result = super().save(*args, **kwargs)

        # Evita borrar antes de que Django haya guardado la nueva imagen y la BD.
        for field_name in self.IMAGE_FIELDS:
            if field_name not in saved_fields:
                continue
            previous = old_paths.get(field_name)
            current = getattr(self, field_name).name or ''
            if previous and previous != current:
                _schedule_unused_image_deletion(previous, field_name)
        return result


class ProductFeature(TimeStampedModel):
    # CASCADE: una característica no existe sin su producto.
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='features', verbose_name='producto')
    title = models.CharField('título', max_length=80)
    description = models.TextField('contenido', max_length=300)
    order = models.PositiveIntegerField('orden', default=0)
    is_active = models.BooleanField('activo', default=True)

    class Meta:
        verbose_name = 'característica'
        verbose_name_plural = 'características'
        ordering = ['order', 'pk']

    def __str__(self):
        return self.title


class ProductDocument(TimeStampedModel):
    class DocumentType(models.TextChoices):
        DATASHEET = 'ficha', 'Ficha técnica'
        CATALOG = 'catalogo', 'Catálogo'
        MANUAL = 'manual', 'Manual'
        CERTIFICATE = 'certificado', 'Certificado'
        OTHER = 'otro', 'Otro'

    # PROTECT: documentación publicada; no se borra por accidente al eliminar el producto.
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name='documents', verbose_name='producto')
    title = models.CharField('título', max_length=150)
    document_type = models.CharField('tipo', max_length=20, choices=DocumentType.choices)
    file = models.FileField('archivo PDF', upload_to='products/documents/', validators=pdf_validators(10),
                            help_text='Solo PDF aprobado para distribución. Máx. 10 MB.')
    order = models.PositiveIntegerField('orden', default=0)
    is_active = models.BooleanField('activo', default=True)

    class Meta:
        verbose_name = 'documento'
        verbose_name_plural = 'documentos'
        ordering = ['order', 'pk']

    def __str__(self):
        return self.title


# LIMPIEZA DE ARCHIVOS | FILE CLEANUP: solo tras confirmar transacción.
def _schedule_unused_image_deletion(name, field_name):
    storage = Product._meta.get_field(field_name).storage
    from apps.core.image_cleanup import schedule_unused_image_deletion
    schedule_unused_image_deletion(name, storage)


@receiver(post_delete, sender=Product)
def remove_product_images_after_delete(sender, instance, **kwargs):
    """Limpia imágenes si se elimina un Producto (también borrado masivo)."""
    for field_name in Product.IMAGE_FIELDS:
        name = getattr(instance, field_name).name
        if name:
            _schedule_unused_image_deletion(name, field_name)


class ProductCatalogSEO(PageSEOFields, TimeStampedModel):
    """Ficha general de Productos. Conserva la tabla e identidad SEO anteriores."""
    page_title = models.CharField('Etiqueta de portada (H1)', max_length=100, default='Productos')
    hero_heading = models.CharField('Título principal de portada (H2)', max_length=220, default='Soluciones avícolas presentadas de forma clara y profesional')
    hero_image = models.ImageField('Fotografía de portada', upload_to='products/page/', blank=True, help_text='Opcional. WebP optimizado. Vacía: cabecera del producto destacado, imagen principal o respaldo STATIC.')
    proposal_heading = models.CharField('Título de la propuesta', max_length=160, default='Nuestra propuesta de productos')
    proposal_points = models.TextField('Puntos de la propuesta', blank=True, max_length=1200, help_text='Hasta seis puntos, uno por línea. Vacío: propuesta automática del producto destacado y textos de respaldo.')
    all_categories_label = models.CharField('Etiqueta del filtro general', max_length=60, default='Todos')
    featured_label = models.CharField('Etiqueta de producto destacado', max_length=60, default='Destacado')
    inquiry_button_text = models.CharField('Texto general del botón de consulta', max_length=40, default='Solicitar información', help_text='Se utiliza cuando el producto no tiene texto propio.')

    class Meta:
        verbose_name = 'contenido de Productos'
        verbose_name_plural = 'contenido de Productos'

    def __str__(self):
        return self.page_title

    @classmethod
    def get_current(cls):
        return cls.objects.order_by('pk').first() or cls()

    def clean(self):
        super().clean()
        from django.core.exceptions import ValidationError
        if not self.pk and type(self).objects.exists():
            raise ValidationError('Ya existe la ficha de Productos; edita la existente.')
        if len(self.custom_proposal) > 6:
            raise ValidationError({'proposal_points': 'Escribe un máximo de seis puntos, uno por línea.'})

    @property
    def custom_proposal(self):
        return [line.strip() for line in self.proposal_points.splitlines() if line.strip()]

    def save(self, *args, **kwargs):
        update_fields = kwargs.get('update_fields')
        if (update_fields is None or 'hero_image' in update_fields) and self.hero_image and not self.hero_image._committed:
            self.hero_image = optimize_product_upload(self.hero_image)
        return super().save(*args, **kwargs)
