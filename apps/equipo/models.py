from apps.core.seo_fields import PageSEOFields
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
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
    department = models.ForeignKey('TeamDepartment', verbose_name='departamento', on_delete=models.SET_NULL, null=True, blank=True, related_name='members')
    team_focus_x = models.PositiveSmallIntegerField('Equipo · posición horizontal (%)', default=50, validators=[MinValueValidator(0), MaxValueValidator(100)])
    team_focus_y = models.PositiveSmallIntegerField('Equipo · posición vertical (%)', default=50, validators=[MinValueValidator(0), MaxValueValidator(100)])
    team_zoom = models.PositiveSmallIntegerField('Equipo · zoom (%)', default=100, validators=[MinValueValidator(100), MaxValueValidator(200)])
    contact_focus_x = models.PositiveSmallIntegerField('Contacto · posición horizontal (%)', default=50, validators=[MinValueValidator(0), MaxValueValidator(100)])
    contact_focus_y = models.PositiveSmallIntegerField('Contacto · posición vertical (%)', default=50, validators=[MinValueValidator(0), MaxValueValidator(100)])
    contact_zoom = models.PositiveSmallIntegerField('Contacto · zoom (%)', default=100, validators=[MinValueValidator(100), MaxValueValidator(200)])
    whatsapp = models.CharField('WhatsApp', max_length=30, blank=True, validators=[validate_phone], help_text='Con código de país. Solo si se autoriza su publicación.')
    show_in_team = models.BooleanField('mostrar en Equipo', default=True)
    show_in_contact = models.BooleanField('habilitar como responsable de Contacto', default=False, help_text='Autoriza mostrar la información de contacto del integrante seleccionado como responsable de su departamento.')
    contact_show_email = models.BooleanField('mostrar correo en Contacto', default=True)
    contact_email_source = models.CharField('origen del correo en Contacto', max_length=12, choices=[('auto', 'Automático (responsable: departamento; otros: individual)'), ('department', 'Correo institucional del departamento'), ('individual', 'Correo individual del integrante')], default='auto', help_text='Solo se publica el correo seleccionado si está autorizado. No se sustituye por otro correo si falta o está oculto.')
    contact_show_phone = models.BooleanField('mostrar teléfono en Contacto', default=True)
    contact_phone_source = models.CharField('origen del teléfono en Contacto', max_length=12, choices=[('auto', 'Automático (responsable: departamento; otros: individual)'), ('department', 'Institucional del departamento'), ('individual', 'Individual del integrante')], default='auto', help_text='Solo se publica el canal seleccionado si está autorizado. Sin respaldo de otro número.')
    contact_show_whatsapp = models.BooleanField('mostrar WhatsApp en Contacto', default=True)
    contact_whatsapp_source = models.CharField('origen del WhatsApp en Contacto', max_length=12, choices=[('auto', 'Automático (responsable: departamento; otros: individual)'), ('department', 'Institucional del departamento'), ('individual', 'Individual del integrante')], default='auto', help_text='Solo se publica el canal seleccionado si está autorizado. Sin respaldo de otro número.')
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
    def contact_image(self):
        return self.photo

    @staticmethod
    def _crop_style(x, y, zoom):
        # Numeric values only; clamping also protects legacy/bulk updates.
        x, y = (max(0, min(100, int(v))) for v in (x, y))
        zoom = max(100, min(200, int(zoom))) / 100
        return f'object-position:{x}% {y}%;transform-origin:{x}% {y}%;transform:scale({zoom:.2f});'

    @property
    def team_crop_style(self):
        return self._crop_style(self.team_focus_x, self.team_focus_y, self.team_zoom)

    @property
    def contact_crop_style(self):
        return self._crop_style(self.contact_focus_x, self.contact_focus_y, self.contact_zoom)

    @property
    def phone_link(self):
        digits = ''.join(ch for ch in self.phone if ch.isdigit())
        return ('+' + digits if self.phone.strip().startswith('+') else digits) if digits else ''


class TeamDepartment(TeamImageMixin, SlugFromNameMixin, TimeStampedModel):
    """Departamento dinámico de Equipo y canal institucional de atención."""
    IMAGE_FIELDS = ('photo',)
    name = models.CharField('nombre del departamento', max_length=120)
    slug = models.SlugField('identificador', max_length=140, unique=True, blank=True, help_text='Mantener ventas e informacion para los enlaces corporativos existentes.')
    heading = models.CharField('título para Contacto', max_length=140, blank=True)
    description = models.TextField('descripción para Contacto', max_length=500, blank=True)
    photo = models.ImageField('fotografía horizontal del departamento', upload_to='team/departments/', blank=True)
    responsible = models.ForeignKey('TeamMember', verbose_name='responsable principal', on_delete=models.SET_NULL, null=True, blank=True, related_name='responsible_departments', help_text='Opcional. Debe pertenecer a este departamento y estar habilitado para Contacto.')
    email = models.EmailField('correo institucional', blank=True, help_text='Correo electrónico propio del departamento.')
    show_institutional_email = models.BooleanField('publicar correo institucional', default=True, help_text='Autoriza el correo institucional en los canales corporativos y en Contacto según sus permisos. El footer tiene además su propio interruptor.')
    phone = models.CharField('teléfono institucional', max_length=30, blank=True, validators=[validate_phone], help_text='Opcional. No se usa el teléfono de otro departamento.')
    whatsapp = models.CharField('WhatsApp institucional', max_length=30, blank=True, validators=[validate_phone], help_text='Con código de país. Opcional.')
    whatsapp_message = models.CharField('mensaje inicial de WhatsApp', max_length=500, blank=True, help_text='Variables disponibles: {departamento}, {seccion}, {producto}, {linea}, {referencia}.')
    show_email = models.BooleanField('mostrar correo', default=True)
    show_phone = models.BooleanField('mostrar teléfono y botón Llamar', default=True)
    show_whatsapp = models.BooleanField('mostrar WhatsApp y botón en Contacto', default=True)
    footer_show_email = models.BooleanField('Footer · Correo', default=True, help_text='Mostrar este correo en el pie de página. Requiere también Publicar correo institucional.')
    footer_show_phone = models.BooleanField('Footer · Teléfono', default=False, help_text='Mostrar el teléfono institucional con enlace de llamada en el pie de página.')
    footer_show_whatsapp = models.BooleanField('Footer · WhatsApp', default=False, help_text='Mostrar el WhatsApp institucional en el pie de página. Requiere WhatsApp global activo y número con código de país.')
    show_in_contact = models.BooleanField('mostrar departamento en Contacto', default=True)
    order = models.PositiveIntegerField('orden', default=0)
    is_active = models.BooleanField('activo', default=True)

    class Meta:
        verbose_name = 'departamento'
        verbose_name_plural = 'departamentos'
        ordering = ['order', 'pk']

    def __str__(self):
        return self.name

    def clean(self):
        super().clean()
        if self.pk:
            previous = type(self).objects.filter(pk=self.pk).values_list('slug', flat=True).first()
            if previous in ('ventas', 'informacion') and self.slug != previous:
                raise ValidationError({'slug': 'Este identificador se utiliza en los enlaces corporativos y debe conservarse.'})
        if self.responsible_id:
            member = self.responsible
            if not self.pk or member.department_id != self.pk or not member.is_active or not member.show_in_contact:
                raise ValidationError({'responsible': 'Selecciona un integrante activo de este departamento, habilitado para Contacto.'})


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


@receiver(post_delete, sender=TeamDepartment)
@receiver(post_delete, sender=TeamMember)
@receiver(post_delete, sender=TeamPage)
def delete_team_images_after_record_deletion(sender, instance, **kwargs):
    for field in instance.IMAGE_FIELDS:
        file = getattr(instance, field)
        if file and file.name:
            schedule_unused_team_image_delete(file.name, sender._meta.get_field(field).storage)

# GRAVIOR_EQUIPO_IMAGES_V1
