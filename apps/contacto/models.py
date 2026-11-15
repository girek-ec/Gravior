from apps.core.seo_fields import PageSEOFields
from django.db import models
from django.db.models.signals import post_delete
from django.dispatch import receiver

from apps.core.models import TimeStampedModel
from apps.core.validators import validate_phone, validate_link
from .image_processing import ContactImageMixin, schedule_unused_contact_image_delete


class ContactReason(TimeStampedModel):
    name = models.CharField('motivo', max_length=80, help_text='Ej.: Genética, Productos, Calidad y bioseguridad.')
    order = models.PositiveIntegerField('orden', default=0)
    is_active = models.BooleanField('activo', default=True,
                                    help_text='Desactiva un motivo para quitarlo del formulario sin borrar los mensajes asociados.')

    class Meta:
        verbose_name = 'motivo de consulta'
        verbose_name_plural = 'motivos de consulta'
        ordering = ['order', 'pk']

    def __str__(self):
        return self.name


class ContactMessage(TimeStampedModel):
    """Mensaje recibido desde el formulario de contacto. Los datos enviados no se editan en el admin."""

    name = models.CharField('nombre', max_length=120)
    company = models.CharField('empresa', max_length=150, blank=True)
    position = models.CharField('cargo', max_length=120, blank=True)
    city = models.CharField('ciudad', max_length=100, blank=True)
    phone = models.CharField('teléfono', max_length=30, blank=True, validators=[validate_phone])
    whatsapp = models.CharField('WhatsApp', max_length=30, blank=True, validators=[validate_phone])
    email = models.EmailField('correo')
    # PROTECT: un motivo con mensajes no se borra (se desactiva) para no perder la clasificación.
    reason = models.ForeignKey(ContactReason, on_delete=models.PROTECT, null=True, blank=True,
                               related_name='messages', verbose_name='motivo')
    message = models.TextField('consulta', max_length=3000)
    privacy_accepted = models.BooleanField('aceptó la política de privacidad', default=False)
    is_read = models.BooleanField('leído', default=False)
    is_answered = models.BooleanField('respondido', default=False)
    is_archived = models.BooleanField('archivado', default=False)

    class Meta:
        verbose_name = 'mensaje recibido'
        verbose_name_plural = 'mensajes recibidos'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.name} <{self.email}>'

# GRAVIOR_CONTACTO_MODELOS_V1 | Configuración por secciones, sin cambiar el buzón.
class ContactPage(PageSEOFields, ContactImageMixin, TimeStampedModel):
    """Configuración única del contenido editorial público de Contacto."""
    IMAGE_FIELDS = ('hero_image', 'section_background_image', 'form_decoration_image', 'nosotros_vision_image', 'nosotros_vision_decoration_image')
    # CO-01 | Portada
    page_title = models.CharField('01 · Etiqueta de portada', max_length=100, blank=True, default='Contacto')
    hero_heading = models.CharField('01 · Título principal', max_length=220, blank=True, default='Hablemos sobre sus necesidades avícolas')
    hero_image = models.ImageField('01 · Fotografía de portada', upload_to='contact/page/', blank=True, help_text='Opcional. JPG/PNG/WebP u otro formato legible por Pillow; se almacena solo como WebP optimizado.')
    # CO-02 | Canales de atención
    marquee_text = models.CharField('02 · Frase decorativa horizontal', max_length=220, blank=True, default='Genética, calidad, tecnología, confianza y eficiencia.')
    # CO-03 | Banner
    section_background_image = models.ImageField('03 · Fotografía panorámica', upload_to='contact/page/', blank=True, help_text='Opcional. Se usa respaldo de static si queda vacío.')
    # CO-04 | Formulario
    form_heading = models.CharField('04 · Título del formulario', max_length=180, blank=True, default='¿Cómo podemos ayudarle?')
    form_decoration_image = models.ImageField('04 · Decoración lateral', upload_to='contact/page/', blank=True)
    # CO-05 | Mapa
    map_eyebrow = models.CharField('05 · Etiqueta del mapa', max_length=100, blank=True, default='Nuestra ubicación')
    map_button_text = models.CharField('05 · Texto del enlace a Maps', max_length=80, blank=True, default='Ver en Google Maps')
    map_phone_prompt = models.CharField('05 · Introducción al teléfono', max_length=120, blank=True, default='¿Tiene alguna consulta?')

    # NO-02 | Imágenes de Nuestra visión: aparecen en la página NOSOTROS, se gestionan desde Contacto.
    nosotros_vision_image = models.ImageField(
        'NO-02 · Fotografía principal de Nuestra visión', upload_to='contact/page/nosotros/', blank=True,
        help_text='Imagen principal del bloque NO-02 en Nosotros. Si está vacía, se conserva la imagen anterior de About o el respaldo STATIC.'
    )
    nosotros_vision_decoration_image = models.ImageField(
        'NO-02 · Imagen decorativa de Nuestra visión', upload_to='contact/page/nosotros/', blank=True,
        help_text='Imagen superpuesta del bloque NO-02 en Nosotros. Es opcional: si está vacía, no se dibuja ninguna imagen rota.'
    )

    class Meta:
        verbose_name = 'contenido de Contacto'
        verbose_name_plural = 'contenido de Contacto'

    def __str__(self):
        return 'Contacto · Contenido por secciones'

    @classmethod
    def get_current(cls):
        obj = cls.objects.order_by('pk').first()
        if obj is None:
            obj, _ = cls.objects.get_or_create(pk=1)
        return obj


@receiver(post_delete, sender=ContactPage)
def delete_contact_images_after_delete(sender, instance, **kwargs):
    for field in instance.IMAGE_FIELDS:
        image = getattr(instance, field)
        if image and image.name:
            schedule_unused_contact_image_delete(image.name, sender._meta.get_field(field).storage)
