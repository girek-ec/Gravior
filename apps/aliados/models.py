from apps.core.seo_fields import PageSEOFields
from django.db import models
from django.db.models.signals import post_delete
from django.dispatch import receiver

from apps.core.models import SlugFromNameMixin, TimeStampedModel
from .image_processing import PartnerImageMixin, schedule_partner_image_deletion


class Partner(PartnerImageMixin, SlugFromNameMixin, TimeStampedModel):
    """Aliado o respaldo estratégico publicado con autorización (logo oficial sin modificar)."""
    IMAGE_FIELDS = ('logo', 'image')

    name = models.CharField('nombre', max_length=120)
    slug = models.SlugField('identificador', max_length=140, unique=True, blank=True,
                            help_text='Se genera automáticamente desde el nombre.')
    logo = models.ImageField('logo oficial', upload_to='partners/', blank=True, help_text='Opcional. Logo autorizado; conversión automática a WebP sin pérdida, sin deformar proporciones ni transparencia.')
    description = models.TextField('reseña de la relación', max_length=400, blank=True,
                                   help_text='Solo texto aprobado por ambas partes. Aparece en el carrusel de Aliados.')
    alliance_type = models.CharField('tipo de relación', max_length=80, blank=True,
                                     help_text='Ej.: Genética, Soporte técnico, Tecnología.')
    website = models.URLField('sitio web oficial', max_length=300, blank=True)
    image = models.ImageField('fotografía de la tarjeta', upload_to='partners/images/', blank=True, help_text='Opcional. WebP optimizado; si se deja vacío aparece el respaldo de static.')
    is_featured = models.BooleanField('destacado', default=False,
                                      help_text='Reservado para una sección de aliados en el inicio (la maqueta actual no la tiene).')
    order = models.PositiveIntegerField('orden', default=0)
    is_active = models.BooleanField('activo', default=True)

    class Meta:
        verbose_name = 'aliado estratégico'
        verbose_name_plural = 'aliados estratégicos'
        ordering = ['order', 'pk']

    def __str__(self):
        return self.name

class PartnerPage(PageSEOFields, PartnerImageMixin, TimeStampedModel):
    """Contenido editorial de AL-01, AL-02 y AL-03, un único registro."""
    IMAGE_FIELDS = ('hero_image', 'intro_image', 'decoration_image', 'proof_image')
    # AL-01 · Portada
    page_title = models.CharField('AL-01 · Etiqueta de portada', max_length=100, blank=True, default='Aliados')
    hero_heading = models.CharField('AL-01 · Título principal', max_length=220, blank=True, default='Relaciones estratégicas que respaldan nuestra propuesta')
    hero_image = models.ImageField('AL-01 · Fotografía de portada', upload_to='partners/page/', blank=True)
    # AL-02 · Presentación
    decoration_image = models.ImageField('AL-02 · Imagen decorativa lateral', upload_to='partners/page/', blank=True)
    intro_image = models.ImageField('AL-02 · Fotografía introductoria', upload_to='partners/page/', blank=True)
    intro_eyebrow = models.CharField('AL-02 · Etiqueta superior', max_length=100, blank=True, default='Nuestros aliados')
    intro_heading = models.CharField('AL-02 · Título principal', max_length=220, blank=True, default='Alianzas que fortalecen confianza, conocimiento y proyección')
    intro_description = models.TextField('AL-02 · Descripción corporativa', blank=True, default='GRAVIOR valora relaciones estratégicas de largo plazo con organizaciones y referentes que aportan respaldo, conocimiento y valor al sector avícola.')
    primary_button_text = models.CharField('AL-02 · Texto del botón principal', max_length=80, blank=True, default='Conocer alianzas')
    primary_button_url = models.CharField('AL-02 · Enlace del botón principal', max_length=500, blank=True, default='#gravior-aliados-03')
    secondary_button_text = models.CharField('AL-02 · Texto del botón secundario', max_length=80, blank=True, default='Contactarnos')
    secondary_button_url = models.CharField('AL-02 · Enlace del botón secundario', max_length=500, blank=True, default='/contacto/')
    proof_image = models.ImageField('AL-02 · Imagen de respaldo', upload_to='partners/page/', blank=True)
    proof_highlight = models.CharField('AL-02 · Texto destacado', max_length=100, blank=True, default='GRAVIOR')
    proof_caption = models.CharField('AL-02 · Texto complementario', max_length=220, blank=True, default='Alianzas construidas para fortalecer nuestra propuesta de valor.')
    # AL-03 · Tarjetas
    cards_heading = models.CharField('AL-03 · Título de la sección', max_length=180, blank=True, default='Aliados')
    cards_description = models.TextField('AL-03 · Descripción introductoria', blank=True, default='Conoce las organizaciones que respaldan nuestra propuesta de valor.')

    class Meta:
        verbose_name = 'contenido de la página Aliados'
        verbose_name_plural = 'contenido de la página Aliados'

    def __str__(self):
        return 'Aliados · Contenido por secciones'

    @classmethod
    def get_current(cls):
        obj = cls.objects.order_by('pk').first()
        if obj is None:
            obj, _ = cls.objects.get_or_create(pk=1)
        return obj


@receiver(post_delete, sender=Partner)
@receiver(post_delete, sender=PartnerPage)
def remove_partner_images(sender, instance, **kwargs):
    for field in instance.IMAGE_FIELDS:
        image = getattr(instance, field)
        if image and image.name:
            schedule_partner_image_deletion(image.name, sender._meta.get_field(field).storage)
# GRAVIOR_ALIADOS_IMAGES_V1
