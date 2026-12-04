from apps.core.seo_fields import PageSEOFields
"""GRAVIOR | Instalaciones: categorías unificadas, contenido editorial e imágenes WebP."""
from django.db import models, transaction
from django.db.models import Q
from django.db.models.signals import post_delete
from django.dispatch import receiver
from apps.core.models import SlugFromNameMixin, TimeStampedModel
from .image_processing import optimize_facility_upload

class FacilityImageMixin:
    """Convierte subidas a WebP y elimina archivos reemplazados si nadie los reutiliza."""
    IMAGE_FIELDS = ()
    def save(self, *args, **kwargs):
        update_fields = kwargs.get('update_fields')
        processed = tuple(x for x in self.IMAGE_FIELDS if update_fields is None or x in update_fields)
        previous = {}
        if self.pk and processed:
            previous = type(self).objects.filter(pk=self.pk).values(*processed).first() or {}
        for name in processed:
            file = getattr(self, name)
            if file and not file._committed:
                setattr(self, name, optimize_facility_upload(file, name))
        result = super().save(*args, **kwargs)
        for name in processed:
            old = previous.get(name) or ''
            new = getattr(self, name).name or ''
            if old and old != new:
                schedule_unused_facility_image_deletion(old, type(self)._meta.get_field(name).storage)
        return result

class FacilityCategory(FacilityImageMixin, SlugFromNameMixin, TimeStampedModel):
    """Única ficha visible del catálogo de áreas de instalaciones."""
    IMAGE_FIELDS = ('main_image',)
    name = models.CharField('categoría', max_length=60)
    title = models.CharField('título corto de la tarjeta', max_length=120, blank=True)
    slug = models.SlugField('identificador', max_length=80, unique=True, blank=True,
                            help_text='Se genera a partir del nombre. Se utiliza en el filtro de la página.')
    summary = models.TextField('texto breve', max_length=200, blank=True)
    description = models.TextField('descripción ampliada', blank=True)
    main_image = models.ImageField('fotografía principal', upload_to='facilities/', blank=True,
                                   help_text='Fotografía de la categoría. Se almacena en WebP optimizado.')
    video_url = models.URLField('vídeo oficial', max_length=500, blank=True)
    order = models.PositiveIntegerField('orden', default=0)
    is_active = models.BooleanField('activo', default=True)
    class Meta:
        verbose_name = 'categoría de instalaciones'
        verbose_name_plural = 'categorías de instalaciones'
        ordering = ['order', 'pk']
    def __str__(self):
        return self.name



class FacilityPage(PageSEOFields, FacilityImageMixin, TimeStampedModel):
    """Único registro de contenido de las secciones IN-01 a IN-07 de Instalaciones."""
    IMAGE_FIELDS = ('hero_image', 'intro_image', 'intro_decoration_image', 'strip_decoration_image',
                    'strip_icon_image', 'purpose_decoration_image', 'purpose_figure_image',
                    'closing_decoration_image', 'closing_banner_image', 'closing_icon_image')
    # IN-01
    page_title = models.CharField('01 · Etiqueta de portada', max_length=100, default='Instalaciones', blank=True)
    hero_heading = models.CharField('01 · Título principal', max_length=200, default='Infraestructura que respalda nuestros procesos', blank=True)
    hero_image = models.ImageField('01 · Fotografía de portada', upload_to='facilities/page/', blank=True)
    # IN-02
    intro_eyebrow = models.CharField('02 · Etiqueta superior', max_length=100, default='Infraestructura GRAVIOR', blank=True)
    intro_heading = models.CharField('02 · Título principal', max_length=220, default='Espacios, tecnología y control para una operación confiable', blank=True)
    intro_description = models.TextField('02 · Descripción', blank=True, default='Las instalaciones forman parte del respaldo operativo de GRAVIOR y se integran a una propuesta basada en calidad, bioseguridad, eficiencia productiva y visión de crecimiento.')
    intro_image = models.ImageField('02 · Fotografía principal', upload_to='facilities/page/', blank=True)
    intro_decoration_image = models.ImageField('02 · Imagen decorativa', upload_to='facilities/page/', blank=True)
    intro_cta_text = models.CharField('02 · Texto botón principal', max_length=80, default='Conocer propuesta', blank=True)
    intro_cta_url = models.CharField('02 · URL botón principal', max_length=500, default='/genetica/', blank=True)
    intro_video_text = models.CharField('02 · Texto botón de video', max_length=80, default='Ver instalaciones', blank=True)
    intro_video_url = models.URLField('02 · URL de video oficial', max_length=500, blank=True)
    # IN-03
    strip_decoration_image = models.ImageField('03 · Imagen decorativa lateral', upload_to='facilities/page/', blank=True)
    strip_icon_image = models.ImageField('03 · Imagen de respaldo pequeña', upload_to='facilities/page/', blank=True)
    strip_text = models.CharField('03 · Frase principal', max_length=240, blank=True, default='Infraestructura orientada a calidad, bioseguridad y eficiencia')
    strip_highlight = models.CharField('03 · Frase destacada', max_length=140, blank=True, default='para respaldar cada proceso.')
    # IN-04
    cards_heading = models.CharField('04 · Título de áreas', max_length=200, blank=True, default='Áreas que respaldan nuestra operación')
    cards_description = models.TextField('04 · Descripción de áreas', blank=True, default='Una estructura preparada para procesos seguros, organizados y escalables.')
    # IN-05
    purpose_eyebrow = models.CharField('05 · Etiqueta superior', max_length=100, blank=True, default='Infraestructura con propósito')
    purpose_heading = models.CharField('05 · Título principal', max_length=220, blank=True, default='Instalaciones alineadas con calidad y bioseguridad')
    purpose_description = models.TextField('05 · Descripción', blank=True, default='La operación se desarrolla bajo criterios de calidad, bioseguridad y eficiencia, con una visión moderna y técnicamente respaldada.')
    purpose_cta_text = models.CharField('05 · Texto del enlace', max_length=80, default='Solicitar información', blank=True)
    purpose_cta_url = models.CharField('05 · URL del enlace', max_length=500, default='/contacto/', blank=True)
    purpose_decoration_image = models.ImageField('05 · Decoración lateral', upload_to='facilities/page/', blank=True)
    purpose_figure_image = models.ImageField('05 · Imagen vertical central', upload_to='facilities/page/', blank=True)
    # IN-07
    closing_decoration_image = models.ImageField('07 · Imagen decorativa', upload_to='facilities/page/', blank=True)
    closing_banner_image = models.ImageField('07 · Fotografía panorámica', upload_to='facilities/page/', blank=True)
    closing_icon_image = models.ImageField('07 · Icono del banner', upload_to='facilities/page/', blank=True)
    closing_heading = models.CharField('07 · Mensaje final', max_length=240, blank=True, default='Infraestructura y equipo trabajando bajo una misma visión')
    closing_cta_text = models.CharField('07 · Texto del botón', max_length=100, blank=True, default='Conocer nuestro equipo')
    closing_cta_url = models.CharField('07 · URL del botón', max_length=500, blank=True, default='/equipo/')
    class Meta:
        verbose_name = 'contenido de instalaciones'
        verbose_name_plural = 'contenido de instalaciones'
    def __str__(self):
        return 'Instalaciones · Contenido por secciones'
    @classmethod
    def get_current(cls):
        instance = cls.objects.order_by('pk').first()
        if instance is None:
            instance, _ = cls.objects.get_or_create(pk=1)
        return instance



# Limpieza posterior a la confirmación de la transacción.
def schedule_unused_facility_image_deletion(name, storage):
    from apps.core.image_cleanup import schedule_unused_image_deletion
    schedule_unused_image_deletion(name, storage)

def _image_paths_query(fields, name):
    query = Q()
    for field in fields:
        query |= Q(**{field: name})
    return query


# Limpieza de imágenes después de eliminar un registro.
@receiver(post_delete, sender=FacilityCategory)
@receiver(post_delete, sender=FacilityPage)
def remove_facility_images_after_delete(sender, instance, **kwargs):
    for field in instance.IMAGE_FIELDS:
        file = getattr(instance, field)
        if file and file.name:
            schedule_unused_facility_image_deletion(
                file.name,
                sender._meta.get_field(field).storage
            )
