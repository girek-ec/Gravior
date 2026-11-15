from apps.core.seo_fields import PageSEOFields
from django.db import models
from django.core.exceptions import ValidationError

from apps.core.image_utils import optimize_uploaded_image
from apps.core.models import SingletonModel, TimeStampedModel
from apps.core.validators import image_validators, validate_link

ICON_HELP = ('Clase de icono incluida en la plantilla (Bootstrap Icons, Font Awesome o Line Icons), '
             'por ejemplo "bi bi-shield-check" o "line-icon-Gear-2".')


class HeroSlide(TimeStampedModel):
    eyebrow = models.CharField('etiqueta superior', max_length=80, blank=True, help_text='Texto corto sobre el título, junto a la etiqueta destacada.')
    title = models.CharField('título principal', max_length=80, help_text='Breve: idealmente menos de 40 caracteres.')
    highlight_text = models.CharField('texto destacado', max_length=30, blank=True, help_text='Etiqueta oscura antes de la etiqueta superior, ej.: GRAVIOR, TECNOLOGÍA.')
    description = models.TextField('descripción breve', max_length=220)
    desktop_image = models.ImageField('imagen del slide', upload_to='hero/', validators=image_validators(5), help_text='Única imagen del slide para escritorio, tablet, móvil y vista previa del botón Siguiente. Puede subir JPG, JPEG, PNG o WebP; se convierte automáticamente a WebP y se optimiza. Recomendado: 1920 × 1100 px, máx. 5 MB.')
    primary_button_text = models.CharField('texto del botón 1', max_length=40, blank=True)
    primary_button_url = models.CharField('enlace del botón 1', max_length=500, blank=True, validators=[validate_link])
    secondary_button_text = models.CharField('texto del botón 2', max_length=40, blank=True)
    secondary_button_url = models.CharField('enlace del botón 2', max_length=500, blank=True, validators=[validate_link], help_text='Se usa si no hay video. Si hay video, el botón 2 abre el video.')
    video_url = models.URLField('video', max_length=500, blank=True, help_text='Enlace de YouTube o Vimeo que abre el botón 2 en una ventana emergente.')
    order = models.PositiveIntegerField('orden', default=0)
    is_active = models.BooleanField('activo', default=True)
    class Meta:
        verbose_name = 'slide principal'
        verbose_name_plural = 'slider principal'
        ordering = ['order', 'pk']
    def __str__(self):
        return self.title
    @property
    def secondary_link(self):
        return self.video_url or self.secondary_button_url
    def save(self, *args, **kwargs):
        if self.desktop_image and getattr(self.desktop_image, '_committed', True) is False:
            self.desktop_image = optimize_uploaded_image(self.desktop_image, max_dimension=2200, quality=84)
        super().save(*args, **kwargs)


class Differential(TimeStampedModel):
    title = models.CharField('título', max_length=80, help_text='Ej.: Calidad, Bioseguridad, Eficiencia.')
    description = models.TextField('descripción', max_length=300, help_text='Mensaje breve.')
    icon_class = models.CharField('clase del icono', max_length=100, blank=True, help_text=ICON_HELP)
    image = models.ImageField('imagen', upload_to='home/differentials/', blank=True, validators=image_validators(1),
                              help_text='Icono o imagen cuadrada de 114 × 114 px. Si existe, reemplaza al icono en el inicio.')
    show_home = models.BooleanField('mostrar en Inicio', default=True)
    show_about = models.BooleanField('mostrar en Nosotros', default=True)
    order = models.PositiveIntegerField('orden', default=0)
    is_active = models.BooleanField('activo', default=True)

    class Meta:
        verbose_name = 'diferencial'
        verbose_name_plural = 'diferenciales'
        ordering = ['order', 'pk']

    def __str__(self):
        return self.title


class Statistic(TimeStampedModel):
    title = models.CharField('nombre del indicador', max_length=60)
    value = models.PositiveIntegerField('valor', help_text='Solo números enteros, sin puntos ni comas.')
    prefix = models.CharField('prefijo', max_length=10, blank=True)
    suffix = models.CharField('sufijo', max_length=10, blank=True, help_text='Ej.: +, %, años.')
    description = models.CharField('contexto breve', max_length=150, blank=True)
    show_home = models.BooleanField('mostrar en Inicio', default=True)
    show_about = models.BooleanField('mostrar en Nosotros', default=True)
    order = models.PositiveIntegerField('orden', default=0)
    is_active = models.BooleanField('activo', default=True,
                                    help_text='Publicar solo cifras oficiales aprobadas por GRAVIOR.')

    class Meta:
        verbose_name = 'indicador'
        verbose_name_plural = 'indicadores'
        ordering = ['order', 'pk']

    def __str__(self):
        return f'{self.title}: {self.prefix}{self.value}{self.suffix}'


class ProcessStep(TimeStampedModel):
    number = models.CharField('número', max_length=5, help_text='Ej.: 01, 02, 03.')
    title = models.CharField('nombre de la etapa', max_length=60)
    description = models.TextField('explicación breve', max_length=300)
    icon_class = models.CharField('clase del icono', max_length=100, blank=True, help_text=ICON_HELP)
    order = models.PositiveIntegerField('orden', default=0)
    is_active = models.BooleanField('activo', default=True)

    class Meta:
        verbose_name = 'etapa del proceso'
        verbose_name_plural = 'proceso de trabajo'
        ordering = ['order', 'pk']

    def __str__(self):
        return f'{self.number} · {self.title}'


class HomePageContent(PageSEOFields, SingletonModel, TimeStampedModel):
    """Contenido exclusivo de Inicio IN-02/03/04, sin duplicar AboutPage."""

    marquee_message_1 = models.CharField('IN-02 · Mensaje 1', max_length=110, default='Genética avícola de alto valor')
    marquee_message_2 = models.CharField('IN-02 · Mensaje 2', max_length=110, default='Calidad y bioseguridad')
    marquee_message_3 = models.CharField('IN-02 · Mensaje 3', max_length=110, default='Confianza y respaldo técnico')
    about_detail_image = models.ImageField('IN-03 · Imagen secundaria', upload_to='home/about/', blank=True,
        validators=image_validators(3), help_text='Opcional. Si está vacía, se utiliza el archivo actual static/crafto/gravior/home/pollo.webp. JPG, PNG o WebP; máximo 3 MB.')
    why_heading = models.CharField('IN-04 · Título principal', max_length=170,
        default='Soluciones integrales para una producción más eficiente')
    why_support_image = models.ImageField('IN-04 · Fotografía de respaldo', upload_to='home/why/', blank=True,
        validators=image_validators(3), help_text='Opcional. Si está vacía, se utiliza static/crafto/gravior/home/respaldo-tecnico.png. JPG, PNG o WebP; máximo 3 MB.')
    why_support_before = models.CharField('IN-04 · Frase de respaldo', max_length=100, default='Respaldo técnico de')
    why_support_emphasis = models.CharField('IN-04 · Texto destacado subrayado', max_length=90, default='especialistas.')

    # IN-05 | Activación segura del orden manual de soluciones.
    use_custom_solution_tabs = models.BooleanField('IN-05 · Usar pestañas elegidas manualmente', default=False,
        help_text='Desactivado: sigue mostrando las pestañas automáticas actuales. Actívalo después de configurar hasta 5 pestañas.')

    # IN-06 | Conocimiento aplicado: textos y fotografías exclusivos de Inicio.
    knowledge_label = models.CharField('IN-06 · Etiqueta superior', max_length=90,
        default='Conocimiento aplicado')
    knowledge_heading = models.CharField('IN-06 · Título principal', max_length=180,
        default='Respuestas para una producción avícola mejor gestionada')
    knowledge_main_image = models.ImageField('IN-06 · Fotografía principal',
        upload_to='home/knowledge/', blank=True, validators=image_validators(4),
        help_text='Opcional; al dejarla vacía se conserva field-main.jpg. JPG/PNG/WebP, máx. 4 MB.')
    knowledge_video_image = models.ImageField('IN-06 · Miniatura del video',
        upload_to='home/knowledge/', blank=True, validators=image_validators(3),
        help_text='Opcional; si se deja vacía se conserva field-video.jpg. JPG/PNG/WebP, máx. 3 MB.')
    knowledge_icon_image = models.ImageField('IN-06 · Icono decorativo de la tarjeta',
        upload_to='home/knowledge/', blank=True, validators=image_validators(1),
        help_text='Opcional; si se deja vacío se conserva field-icon.jpg. PNG/WebP, máx. 1 MB.')
    knowledge_video_url = models.URLField('IN-06 · URL del video corporativo', max_length=500,
        blank=True, help_text='YouTube o Vimeo autorizado. Si está vacío se oculta el botón de reproducción.')
    knowledge_card_title = models.CharField('IN-06 · Texto de tarjeta', max_length=110,
        default='Acompañamiento en campo')
    knowledge_card_label = models.CharField('IN-06 · Cinta inferior', max_length=90,
        default='Soporte técnico')
    knowledge_area_1 = models.ForeignKey('calidad.QualityArea', on_delete=models.SET_NULL,
        related_name='+', null=True, blank=True, verbose_name='IN-06 · Acordeón: área 1')
    knowledge_area_2 = models.ForeignKey('calidad.QualityArea', on_delete=models.SET_NULL,
        related_name='+', null=True, blank=True, verbose_name='IN-06 · Acordeón: área 2')
    knowledge_area_3 = models.ForeignKey('calidad.QualityArea', on_delete=models.SET_NULL,
        related_name='+', null=True, blank=True, verbose_name='IN-06 · Acordeón: área 3')

    # IN-08 | Equipo: encabezado, decoración y lemas de la franja.
    team_label = models.CharField('IN-08 · Etiqueta de equipo', max_length=90, default='Equipo técnico')
    team_heading = models.CharField('IN-08 · Título del equipo', max_length=180,
        default='Especialistas que acompañan cada etapa')
    team_decoration_image = models.ImageField('IN-08 · Imagen decorativa opcional',
        upload_to='home/team/', blank=True, validators=image_validators(2),
        help_text='Dejar vacío para no mostrar decoración. No se usa la imagen de gimnasio de Crafto.')
    team_marquee_1 = models.CharField('IN-08 · Lema animado 1', max_length=140,
        default='Genética que impulsa el futuro avícola.')
    team_marquee_2 = models.CharField('IN-08 · Lema animado 2', max_length=140,
        default='Calidad y bioseguridad para producir con confianza.')
    team_marquee_3 = models.CharField('IN-08 · Lema animado 3', max_length=140,
        default='Conocimiento técnico al servicio del productor.')

    # IN-09 | Testimonios: ocultos hasta que existan testimonios autorizados.
    show_testimonials = models.BooleanField('IN-09 · Publicar sección de testimonios', default=False,
        help_text='Solo será visible si existen testimonios activos con autorización verificada.')
    testimonials_label = models.CharField('IN-09 · Etiqueta', max_length=100,
        default='Experiencias y confianza')
    testimonials_heading = models.CharField('IN-09 · Título', max_length=180,
        default='Relaciones construidas con el sector avícola')
    testimonials_summary = models.CharField('IN-09 · Frase inferior (opcional)', max_length=230,
        blank=True, help_text='Se muestra solamente cuando hay testimonios publicados.')

    class Meta:
        verbose_name = 'contenido especial de Inicio (IN-02 a IN-09)'
        verbose_name_plural = 'contenido especial de Inicio (IN-02 a IN-09)'

    def __str__(self):
        return 'Inicio · Mensajes, Sobre GRAVIOR y Diferenciales'

    def save(self, *args, **kwargs):
        for field_name in ('about_detail_image', 'why_support_image', 'knowledge_main_image',
                           'knowledge_video_image', 'knowledge_icon_image', 'team_decoration_image'):
            image = getattr(self, field_name)
            if image and getattr(image, '_committed', True) is False:
                setattr(self, field_name, optimize_uploaded_image(image, max_dimension=1800, quality=84))
        super().save(*args, **kwargs)


class HomeSolutionTab(TimeStampedModel):
    """IN-05: referencia editable a un contenido existente, sin duplicarlo."""
    genetic_line = models.ForeignKey('genetica.GeneticLine', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+', verbose_name='Línea genética')
    product = models.ForeignKey('productos.Product', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+', verbose_name='Producto')
    quality_area = models.ForeignKey('calidad.QualityArea', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+', verbose_name='Área de calidad')
    label_override = models.CharField('Nombre de pestaña (opcional)', max_length=90,
        blank=True, help_text='Vacío: se toma el nombre del contenido vinculado.')
    title_override = models.CharField('Título de la sección (opcional)', max_length=220,
        blank=True, help_text='Vacío: se utiliza el resumen o descripción del contenido vinculado.')
    text_override = models.TextField('Descripción especial para Inicio (opcional)', max_length=600,
        blank=True, help_text='Vacío: se utiliza la descripción de la ficha vinculada.')
    focus_override = models.CharField('Enfoque destacado (opcional)', max_length=120, blank=True)
    image_override = models.ImageField('Fotografía exclusiva para esta pestaña (opcional)',
        upload_to='home/solutions/', blank=True, validators=image_validators(4),
        help_text='Vacío: se utiliza la imagen del contenido vinculado. JPG/PNG/WebP, máximo 4 MB.')
    url_override = models.CharField('Enlace del botón (opcional)', max_length=500,
        blank=True, validators=[validate_link], help_text='Vacío: usa el enlace de Genética, Producto o Calidad.')
    order = models.PositiveIntegerField('Orden de pestaña', default=0)
    is_active = models.BooleanField('Mostrar en Inicio', default=True)

    class Meta:
        ordering = ('order', 'pk')
        verbose_name = 'IN-05 · Pestaña de solución'
        verbose_name_plural = 'IN-05 · Pestañas de soluciones'

    def __str__(self):
        source = self.genetic_line or self.product or self.quality_area
        return self.label_override or (str(source) if source else f'Pestaña {self.pk or "nueva"}')

    def clean(self):
        super().clean()
        chosen = sum(bool(x) for x in (self.genetic_line_id, self.product_id, self.quality_area_id))
        if chosen != 1:
            raise ValidationError('Selecciona exactamente un origen: línea genética, producto o área de calidad.')

    def save(self, *args, **kwargs):
        if self.image_override and getattr(self.image_override, '_committed', True) is False:
            self.image_override = optimize_uploaded_image(self.image_override, max_dimension=1800, quality=84)
        super().save(*args, **kwargs)


class HomeTestimonial(TimeStampedModel):
    # IN-09 | Publicar exclusivamente referencias comerciales autorizadas.
    person_name = models.CharField('Nombre de la persona o empresa', max_length=130)
    role = models.CharField('Cargo o relación comercial (opcional)', max_length=110, blank=True)
    company = models.CharField('Empresa (opcional)', max_length=130, blank=True)
    quote = models.TextField('Testimonio aprobado', max_length=650)
    photo = models.ImageField('Fotografía autorizada (opcional)', upload_to='home/testimonials/',
        blank=True, validators=image_validators(2),
        help_text='Solo si existe autorización para publicar la imagen; JPG/PNG/WebP máx. 2 MB.')
    publication_authorized = models.BooleanField('Autorización de publicación verificada', default=False,
        help_text='Marcar exclusivamente después de comprobar la autorización del titular.')
    is_active = models.BooleanField('Mostrar en Inicio', default=False)
    order = models.PositiveIntegerField('Orden', default=0)

    class Meta:
        ordering = ('order', 'pk')
        verbose_name = 'IN-09 · Testimonio autorizado'
        verbose_name_plural = 'IN-09 · Testimonios autorizados'

    def __str__(self):
        return self.person_name

    def save(self, *args, **kwargs):
        if self.photo and getattr(self.photo, '_committed', True) is False:
            self.photo = optimize_uploaded_image(self.photo, max_dimension=1200, quality=84)
        super().save(*args, **kwargs)
