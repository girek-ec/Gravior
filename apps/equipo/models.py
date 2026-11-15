from apps.core.seo_fields import PageSEOFields
from django.db import models
from django.db.models.signals import post_delete
from django.dispatch import receiver

from apps.core.models import SlugFromNameMixin, TimeStampedModel
from apps.core.validators import validate_phone
from .image_processing import TeamImageMixin, schedule_unused_team_image_delete

PRIVATE_DATA_HELP = 'Solo si la persona autorizó publicarlo. Si se deja vacío no se muestra en la web.'


class TeamMember(TeamImageMixin, SlugFromNameMixin, TimeStampedModel):
    """Integrante que se muestra públicamente. No publicar nombres, cargos ni datos personales sin aprobación."""

    IMAGE_FIELDS = ('photo',)

    name = models.CharField('nombre', max_length=120)
    slug = models.SlugField('identificador', max_length=140, unique=True, blank=True,
                            help_text='Se genera automáticamente desde el nombre. Útil si luego existe una página de detalle.')
    position = models.CharField('cargo', max_length=120)
    specialty = models.CharField('especialidad', max_length=120, blank=True)
    short_bio = models.TextField('resumen', max_length=400, help_text='Texto breve aprobado por la persona.')
    biography = models.TextField('biografía completa', blank=True,
                                 help_text='Aún no se muestra en la web (no hay página de detalle).')
    photo = models.ImageField('fotografía', upload_to='team/', blank=True, help_text='Opcional. Cualquier dimensión razonable: se guarda solo el WebP optimizado. Únicamente fotos autorizadas.')
    email = models.EmailField('correo', blank=True, help_text=PRIVATE_DATA_HELP)
    phone = models.CharField('teléfono', max_length=30, blank=True, validators=[validate_phone], help_text=PRIVATE_DATA_HELP)
    linkedin_url = models.URLField('perfil de LinkedIn', max_length=300, blank=True, help_text=PRIVATE_DATA_HELP)
    is_featured = models.BooleanField('mostrar en Inicio', default=False)
    is_team_lead = models.BooleanField('perfil principal de Equipo', default=False, help_text='Se elige el primer integrante activo marcado; si ninguno está marcado, se utiliza el primero según el orden. No afecta Inicio.')
    order = models.PositiveIntegerField('orden', default=0)
    is_active = models.BooleanField('activo', default=True)

    class Meta:
        verbose_name = 'integrante'
        verbose_name_plural = 'miembros del equipo técnico'
        ordering = ['order', 'pk']

    def __str__(self):
        return self.name

    @property
    def phone_link(self):
        digits = ''.join(ch for ch in self.phone if ch.isdigit())
        return ('+' + digits if self.phone.strip().startswith('+') else digits) if digits else ''


class TeamPage(PageSEOFields, TeamImageMixin, TimeStampedModel):
    """Contenido institucional de las tres secciones públicas de Equipo."""
    IMAGE_FIELDS = ('hero_image', 'intro_decoration_image', 'intro_round_image', 'section_decoration_image')
    # EQ-01 · Portada
    page_title = models.CharField('01 · Etiqueta de portada', max_length=100, blank=True, default='Equipo')
    hero_heading = models.CharField('01 · Título principal', max_length=220, blank=True, default='Experiencia y conocimiento al servicio del sector avícola')
    hero_image = models.ImageField('01 · Fotografía de portada', upload_to='team/page/', blank=True)
    # EQ-02 · Presentación
    intro_heading = models.CharField('02 · Título principal', max_length=220, blank=True, default='Un equipo comprometido con calidad, eficiencia y confianza')
    intro_decoration_image = models.ImageField('02 · Imagen decorativa (sin firmas ficticias)', upload_to='team/page/', blank=True)
    intro_round_image = models.ImageField('02 · Fotografía circular', upload_to='team/page/', blank=True)
    intro_callout_title = models.CharField('02 · Frase destacada', max_length=160, blank=True, default='Personas que respaldan la propuesta GRAVIOR.')
    intro_callout_description = models.TextField('02 · Descripción corporativa', blank=True, default='Nuestro equipo humano aporta conocimiento, experiencia y acompañamiento para responder a las necesidades del sector avícola.')
    # EQ-03 · Integrantes y contacto
    section_decoration_image = models.ImageField('03 · Imagen decorativa de fondo', upload_to='team/page/', blank=True)
    contact_cta_text = models.CharField('03 · Texto de contacto', max_length=80, blank=True, default='Contáctenos')
    contact_cta_url = models.CharField('03 · Enlace de contacto', max_length=500, blank=True, default='/contacto/')

    class Meta:
        verbose_name = 'contenido de la página Equipo'
        verbose_name_plural = 'contenido de la página Equipo'

    def __str__(self):
        return 'Equipo · Contenido por secciones'

    @classmethod
    def get_current(cls):
        obj = cls.objects.order_by('pk').first()
        if obj is None:
            obj, _ = cls.objects.get_or_create(pk=1)
        return obj


@receiver(post_delete, sender=TeamMember)
@receiver(post_delete, sender=TeamPage)
def delete_team_images_after_record_deletion(sender, instance, **kwargs):
    for field in instance.IMAGE_FIELDS:
        file = getattr(instance, field)
        if file and file.name:
            schedule_unused_team_image_delete(file.name, sender._meta.get_field(field).storage)

# GRAVIOR_EQUIPO_IMAGES_V1
