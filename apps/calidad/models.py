from apps.core.seo_fields import PageSEOFields
from django.db import models

from apps.core.models import SingletonModel, TimeStampedModel, unique_slug
from apps.core.validators import image_validators, validate_link

ICON_HELP = ('Clase de icono incluida en la plantilla (Bootstrap Icons, Font Awesome o Line Icons), '
             'por ejemplo "line-icon-Gear-2". Si se sube un icono de imagen, se utiliza la imagen.')


class QualityPage(PageSEOFields, SingletonModel, TimeStampedModel):
    """Contenido de la página Calidad y Bioseguridad (una única instancia)."""

    # CAMPOS EXISTENTES: se conservan sus nombres y datos.
    page_title = models.CharField('título', max_length=80)
    intro = models.TextField('introducción', max_length=300,
                             help_text='Titular grande de la cabecera. Se recomienda una frase corta (máximo 90 caracteres visibles).')
    description = models.TextField('descripción principal',
                                   help_text='Párrafo de presentación de la segunda sección; recomendado 140–220 caracteres.')
    main_image = models.ImageField('imagen principal · cabecera horizontal', upload_to='quality/',
                                   validators=image_validators(3),
                                   help_text='Crafto: 960 × 489 px. Recomendado 1920 × 978 px, WebP/JPG/PNG, máximo 3 MB. Se mantiene el campo y las imágenes anteriores.')
    quality_commitment = models.TextField('compromiso de calidad', blank=True)
    biosecurity_approach = models.TextField('enfoque de bioseguridad', blank=True)
    cta_text = models.CharField('texto del llamado a la acción', max_length=150, blank=True)
    cta_url = models.CharField('enlace del llamado a la acción', max_length=500, blank=True,
                               validators=[validate_link], help_text='Ruta interna (/contacto/) o enlace completo.')
    seo_title = models.CharField('título SEO', max_length=70, blank=True,
                                 help_text='Si se deja vacío se usa el de la configuración general.')
    seo_description = models.TextField('descripción SEO', max_length=300, blank=True,
                                       help_text='Si se deja vacía se usa la de la configuración general.')

    # CAMPOS NUEVOS: se añaden solo donde la maqueta necesita contenido independiente.
    decoration_image = models.ImageField('detalle decorativo lateral', upload_to='quality/decoration/', blank=True,
                                         validators=image_validators(1),
                                         help_text='Crafto: 110 × 297 px. Recomendado 220 × 594 px, PNG/WebP transparente. Máximo 1 MB.')
    intro_image = models.ImageField('fotografía vertical de presentación', upload_to='quality/intro/', blank=True,
                                    validators=image_validators(3),
                                    help_text='Crafto: 578 × 691 px. Recomendado 1156 × 1382 px, WebP/JPG/PNG. Máximo 3 MB.')
    intro_eyebrow = models.CharField('etiqueta de presentación', max_length=70, blank=True,
                                    help_text='Texto pequeño sobre el titular; ejemplo: Nuestro compromiso.')
    intro_heading = models.CharField('título de presentación', max_length=140, blank=True,
                                    help_text='Titular principal de la segunda sección, sin punto final.')
    secondary_cta_text = models.CharField('texto del segundo botón', max_length=70, blank=True)
    secondary_cta_url = models.CharField('URL del segundo botón', max_length=500, blank=True,
                                         validators=[validate_link], help_text='Ruta interna o enlace completo.')
    proof_image = models.ImageField('imagen inferior de respaldo', upload_to='quality/proof/', blank=True,
                                    validators=image_validators(1),
                                    help_text='Crafto: 197 × 87 px. Recomendado 394 × 174 px, PNG/WebP transparente. Máximo 1 MB.')
    proof_highlight = models.CharField('texto destacado inferior', max_length=45, blank=True,
                                       help_text='No usar cifras, certificados ni resultados no confirmados por GRAVIOR.')
    proof_caption = models.CharField('frase inferior de respaldo', max_length=130, blank=True)
    cards_heading = models.CharField('título de las tarjetas', max_length=100, blank=True)
    cards_description = models.CharField('subtítulo de las tarjetas', max_length=200, blank=True)

    class Meta:
        verbose_name = 'página de calidad y bioseguridad'
        verbose_name_plural = 'página de calidad y bioseguridad'

    def __str__(self):
        return self.page_title


class QualityArea(TimeStampedModel):
    # CAMPOS EXISTENTES: sin renombrarlos ni cambiar sus relaciones.
    name = models.CharField('nombre del área', max_length=60)
    slug = models.SlugField('identificador', max_length=80, unique=True, blank=True,
                            help_text='Se genera automáticamente desde el nombre.')
    description = models.TextField('descripción', max_length=400)
    icon_class = models.CharField('clase del icono', max_length=100, blank=True, help_text=ICON_HELP)
    image = models.ImageField('imagen', upload_to='quality/areas/', blank=True, validators=image_validators(2),
                              help_text='Foto vertical Crafto: 600 × 672 px. Recomendado 1200 × 1344 px, WebP/JPG/PNG. Máximo 2 MB.')
    order = models.PositiveIntegerField('orden', default=0)
    is_active = models.BooleanField('activo', default=True)

    # CAMPOS NUEVOS: cada tarjeta completa de Crafto se administra de manera individual.
    icon_image = models.ImageField('icono sobre la tarjeta', upload_to='quality/areas/icons/', blank=True,
                                   validators=image_validators(1),
                                   help_text='Ranura Crafto: 108 × 102 px; se visualiza a 60 px de altura. PNG/WebP transparente, máximo 1 MB. Mantener aire alrededor del icono.')
    card_description = models.CharField('descripción corta de tarjeta', max_length=180, blank=True,
                                        help_text='Texto del hover; recomendado 80–120 caracteres. Vacío: usa el inicio de descripción.')
    link_url = models.CharField('enlace de tarjeta', max_length=500, blank=True, validators=[validate_link],
                                help_text='Ruta interna (/contacto/) o URL completa. Si no se indica, utiliza el CTA principal.')

    class Meta:
        verbose_name = 'área'
        verbose_name_plural = 'áreas'
        ordering = ['order', 'pk']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(self, self.name)
        super().save(*args, **kwargs)


class QualityStep(TimeStampedModel):
    # EXISTENTE: las etapas siguen dependiendo de su área. No se modifica.
    quality_area = models.ForeignKey(QualityArea, on_delete=models.CASCADE, related_name='steps',
                                     verbose_name='área')
    number = models.CharField('numeración', max_length=10, blank=True, help_text='Ej.: 01, 02.')
    title = models.CharField('título', max_length=100)
    description = models.TextField('descripción', max_length=500)
    order = models.PositiveIntegerField('orden', default=0)
    is_active = models.BooleanField('activo', default=True)

    class Meta:
        verbose_name = 'etapa'
        verbose_name_plural = 'etapas / procesos'
        ordering = ['order', 'pk']

    def __str__(self):
        return f'{self.number} {self.title}'.strip()
