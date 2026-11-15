from apps.core.seo_fields import PageSEOFields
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
    """Único SEO de /productos/, sin alterar productos ni sus futuros detalles."""
    class Meta:
        verbose_name = 'SEO de la página Productos'
        verbose_name_plural = 'SEO de la página Productos'

    def __str__(self):
        return 'PR-SEO · Página Productos'

    def clean(self):
        super().clean()
        if not self.pk and type(self).objects.exists():
            from django.core.exceptions import ValidationError
            raise ValidationError('Ya existe la configuración SEO del catálogo; edita la ficha existente.')
