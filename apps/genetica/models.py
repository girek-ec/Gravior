from django.db import models
from apps.core.image_utils import optimize_uploaded_image
from apps.core.models import SingletonModel, TimeStampedModel, unique_slug
from apps.core.validators import image_validators, pdf_validators, validate_link
ICON_HELP = ('Clase de icono incluida en la plantilla (Bootstrap Icons, Font Awesome o Line Icons), por ejemplo "bi bi-graph-up-arrow".')
class GeneticsPage(SingletonModel, TimeStampedModel):
    page_title = models.CharField('título de página', max_length=80, default='Genética avícola')
    headline = models.CharField('mensaje principal', max_length=180, default='Potencial genético para una producción eficiente')
    hero_image = models.ImageField('imagen de cabecera', upload_to='genetics/page/', blank=True, validators=image_validators(5), help_text='Puede subir JPG, JPEG, PNG o WebP. Se convierte automáticamente a WebP. Recomendado: 960 × 489 px, máx. 5 MB. Si se deja vacía se usa la imagen estática de respaldo.')
    intro_icon = models.ImageField('icono del bloque introductorio', upload_to='genetics/page/', blank=True, validators=image_validators(1), help_text='Opcional. Recomendado: 48 × 34 px. Si se deja vacío se usa el recurso estático de respaldo.')
    intro_text = models.CharField('texto introductorio', max_length=140, default='Genética respaldada por información técnica para acompañar decisiones de')
    intro_highlight = models.CharField('texto destacado introductorio', max_length=80, default='producción avícola.')
    intro_image = models.ImageField('imagen introductoria', upload_to='genetics/page/', blank=True, validators=image_validators(5), help_text='Puede subir JPG, JPEG, PNG o WebP. Se convierte automáticamente a WebP. Recomendado: 784 × 517 px, máx. 5 MB. Si se deja vacía se usa la imagen estática de respaldo.')
    counter_documents_label = models.CharField('etiqueta contador de documentos', max_length=80, default='Documentos técnicos')
    counter_sections_label = models.CharField('etiqueta contador de áreas', max_length=80, default='Áreas técnicas')
    cta_badge = models.CharField('etiqueta del CTA final', max_length=40, default='Soporte técnico')
    cta_prefix = models.CharField('texto inicial del CTA', max_length=160, default='Consulta la documentación técnica y conoce más sobre')
    cta_highlight = models.CharField('texto destacado del CTA', max_length=80, default='Cobb500')
    cta_suffix = models.CharField('texto final del CTA', max_length=160, default='con el equipo de GRAVIOR.')
    cta_url = models.CharField('enlace del CTA', max_length=500, default='/contacto/', validators=[validate_link])
    line_section_label = models.CharField('etiqueta sección Cobb500', max_length=80, default='Genética Cobb500')
    line_section_title = models.CharField('título sección Cobb500', max_length=180, default='Genética de alto valor para una producción eficiente')
    line_primary_button_text = models.CharField('texto botón principal', max_length=60, default='Solicitar información')
    line_primary_button_url = models.CharField('enlace botón principal', max_length=500, default='/contacto/', validators=[validate_link])
    line_secondary_button_text = models.CharField('texto botón secundario', max_length=60, default='Ver documentación')
    line_secondary_button_url = models.CharField('enlace botón secundario', max_length=500, default='#genetica-tecnica', validators=[validate_link])
    line_support_value = models.CharField('valor destacado respaldo', max_length=80, default='Cobb500')
    line_support_text = models.CharField('texto respaldo', max_length=160, default='genética respaldada por documentación y manejo técnico.')
    features_section_title = models.CharField('título sección características', max_length=120, default='Características de la genética')
    features_section_description = models.CharField('descripción sección características', max_length=220, default='Atributos técnicos que acompañan el potencial productivo de Cobb500.')
    # GRAVIOR_FASE7_GENETICA: decoraciones GE-03 y GE-04, opcionales.
    technical_decoration_image = models.ImageField(
        'GE-03 · Imagen decorativa de las pestañas técnicas',
        upload_to='genetics/page/decor/', blank=True, validators=image_validators(2),
        help_text='Opcional. Si se deja vacía, se utiliza genetics-decoration.webp de Crafto. JPG/PNG/WebP, máx. 2 MB.')
    line_decoration_image = models.ImageField(
        'GE-04 · Imagen decorativa de la línea destacada',
        upload_to='genetics/page/decor/', blank=True, validators=image_validators(2),
        help_text='Opcional. Si se deja vacía, se utiliza genetics-decoration.webp de Crafto. JPG/PNG/WebP, máx. 2 MB.')
    seo_title = models.CharField('título SEO', max_length=70, blank=True)
    seo_description = models.TextField('descripción SEO', max_length=300, blank=True)
    class Meta:
        verbose_name = 'página de genética'
        verbose_name_plural = 'página de genética'
    def __str__(self):
        return self.page_title
    def save(self, *args, **kwargs):
        if self.hero_image and getattr(self.hero_image, '_committed', True) is False:
            self.hero_image = optimize_uploaded_image(self.hero_image, max_dimension=1800, quality=84)
        if self.intro_icon and getattr(self.intro_icon, '_committed', True) is False:
            self.intro_icon = optimize_uploaded_image(self.intro_icon, max_dimension=300, quality=90)
        if self.intro_image and getattr(self.intro_image, '_committed', True) is False:
            self.intro_image = optimize_uploaded_image(self.intro_image, max_dimension=1800, quality=84)
        for field_name in ('technical_decoration_image', 'line_decoration_image'):
            file = getattr(self, field_name)
            if file and getattr(file, '_committed', True) is False:
                setattr(self, field_name, optimize_uploaded_image(file, max_dimension=1400, quality=84))
        super().save(*args, **kwargs)
class GeneticLine(TimeStampedModel):
    name = models.CharField('nombre comercial', max_length=120)
    slug = models.SlugField('identificador para URL', max_length=140, unique=True, blank=True, help_text='Se genera automáticamente desde el nombre. Cámbialo solo si es necesario: es parte de la URL.')
    brand_name = models.CharField('marca genética', max_length=80, blank=True)
    brand_logo = models.ImageField('logo de la marca', upload_to='genetics/brands/', blank=True, validators=image_validators(1), help_text='Solo logos autorizados por la marca. Puede subir PNG o WebP; se optimiza a WebP. Recomendado: aprox. 197 × 87 px, máx. 1 MB.')
    summary = models.TextField('resumen / título de características', max_length=300, help_text='Se muestra como título sobre las tarjetas de características.')
    description = models.TextField('descripción amplia')
    main_image = models.ImageField('imagen principal', upload_to='genetics/', blank=True, validators=image_validators(5), help_text='Puede subir JPG, JPEG, PNG o WebP. Se convierte automáticamente a WebP. Recomendado: 578 × 691 px, máx. 5 MB. Si se deja vacía se usa la imagen estática de respaldo.')
    secondary_image = models.ImageField('fondo de tarjetas', upload_to='genetics/features/', blank=True, validators=image_validators(5), help_text='Una sola imagen de fondo reutilizada en las tarjetas de características. Recomendado: 600 × 672 px. Si se deja vacía se usa la imagen estática de respaldo.')
    application = models.TextField('aplicación / respaldo', blank=True, help_text='Texto breve que aparece junto al logo de la marca al final del bloque principal.')
    is_featured = models.BooleanField('destacar en Inicio', default=False)
    order = models.PositiveIntegerField('orden', default=0)
    is_active = models.BooleanField('activo', default=True)
    seo_title = models.CharField('título SEO', max_length=70, blank=True)
    seo_description = models.TextField('descripción SEO', max_length=300, blank=True)
    class Meta:
        verbose_name = 'línea genética'
        verbose_name_plural = 'líneas genéticas'
        ordering = ['order', 'pk']
    def __str__(self):
        return self.name
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(self, self.name)
        if self.brand_logo and getattr(self.brand_logo, '_committed', True) is False:
            self.brand_logo = optimize_uploaded_image(self.brand_logo, max_dimension=800, quality=90)
        if self.main_image and getattr(self.main_image, '_committed', True) is False:
            self.main_image = optimize_uploaded_image(self.main_image, max_dimension=1800, quality=84)
        if self.secondary_image and getattr(self.secondary_image, '_committed', True) is False:
            self.secondary_image = optimize_uploaded_image(self.secondary_image, max_dimension=1400, quality=82)
        super().save(*args, **kwargs)
class GeneticFeature(TimeStampedModel):
    genetic_line = models.ForeignKey(GeneticLine, on_delete=models.CASCADE, related_name='features', verbose_name='línea genética')
    title = models.CharField('título', max_length=80, help_text='Ej.: Eficiencia productiva, Uniformidad, Robustez.')
    description = models.TextField('descripción', max_length=300, help_text='Texto técnico breve respaldado por documentación autorizada.')
    icon_class = models.CharField('clase del icono', max_length=100, blank=True, help_text=ICON_HELP)
    image = models.ImageField('imagen del banner', upload_to='genetics/features/', blank=True, validators=image_validators(5), help_text='Opcional. Recomendado: 600 × 672 px. Si se deja vacía se usa la imagen secundaria de la línea genética o el fallback estático.')
    icon_image = models.ImageField('icono gráfico', upload_to='genetics/features/icons/', blank=True, validators=image_validators(1), help_text='Opcional. Recomendado: 108 × 102 px. Si se deja vacío se usa el fallback estático.')
    link_url = models.CharField('enlace del banner', max_length=500, default='#genetica-tecnica', validators=[validate_link])
    order = models.PositiveIntegerField('orden', default=0)
    is_active = models.BooleanField('activo', default=True)
    class Meta:
        verbose_name = 'característica genética'
        verbose_name_plural = 'características genéticas'
        ordering = ['order', 'pk']
    def __str__(self):
        return self.title
    def save(self, *args, **kwargs):
        if self.image and getattr(self.image, '_committed', True) is False:
            self.image = optimize_uploaded_image(self.image, max_dimension=1400, quality=82)
        if self.icon_image and getattr(self.icon_image, '_committed', True) is False:
            self.icon_image = optimize_uploaded_image(self.icon_image, max_dimension=400, quality=90)
        super().save(*args, **kwargs)
class GeneticDocument(TimeStampedModel):
    class DocumentType(models.TextChoices):
        DATASHEET = 'ficha', 'Ficha técnica'
        MANUAL = 'manual', 'Manual'
        GUIDE = 'guia', 'Guía'
        COMMERCIAL = 'comercial', 'Comercial'
        OTHER = 'otro', 'Otro'
    genetic_line = models.ForeignKey(GeneticLine, on_delete=models.PROTECT, related_name='documents', verbose_name='línea genética')
    title = models.CharField('título del documento', max_length=180)
    document_type = models.CharField('tipo', max_length=20, choices=DocumentType.choices)
    file = models.FileField('archivo PDF', upload_to='genetics/documents/', validators=pdf_validators(10), help_text='PDF técnico autorizado para consulta o distribución. Máx. 10 MB.')
    order = models.PositiveIntegerField('orden', default=0)
    is_active = models.BooleanField('activo', default=True)
    class Meta:
        verbose_name = 'documento técnico'
        verbose_name_plural = 'documentos técnicos'
        ordering = ['order', 'pk']
    def __str__(self):
        return self.title
class GeneticTechnicalSection(TimeStampedModel):
    title = models.CharField('nombre de la pestaña', max_length=50)
    slug = models.SlugField('identificador', max_length=70, unique=True, blank=True)
    genetic_line = models.ForeignKey(GeneticLine, on_delete=models.SET_NULL, related_name='technical_sections', verbose_name='línea genética', blank=True, null=True)
    order = models.PositiveIntegerField('orden', default=0)
    is_active = models.BooleanField('activo', default=True)
    class Meta:
        verbose_name = 'pestaña técnica'
        verbose_name_plural = 'pestañas técnicas'
        ordering = ['order', 'pk']
    def __str__(self):
        return self.title
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(self, self.title)
        super().save(*args, **kwargs)
class GeneticTechnicalItem(TimeStampedModel):
    section = models.ForeignKey(GeneticTechnicalSection, on_delete=models.CASCADE, related_name='items', verbose_name='pestaña técnica')
    label = models.CharField('etiqueta lateral', max_length=40, help_text='Texto que ocupa el espacio donde la plantilla original mostraba el horario.')
    title = models.CharField('título', max_length=140)
    badge_text = models.CharField('etiqueta superior de la ficha', max_length=30, default='COBB')
    source_name = models.CharField('fuente / nombre', max_length=120, default='Cobb')
    source_role = models.CharField('tipo de contenido', max_length=100, default='Información técnica')
    image = models.ImageField('imagen de la ficha', upload_to='genetics/topics/', blank=True, validators=image_validators(2), help_text='Opcional. Recomendado: 210 × 210 px. Si se deja vacía se usa una imagen estática de respaldo.')
    description = models.TextField('descripción', max_length=900)
    document = models.ForeignKey(GeneticDocument, on_delete=models.SET_NULL, related_name='technical_items', verbose_name='documento relacionado', blank=True, null=True, help_text='Opcional. Si se selecciona, la ficha permite abrir el PDF asociado.')
    order = models.PositiveIntegerField('orden', default=0)
    is_active = models.BooleanField('activo', default=True)
    class Meta:
        verbose_name = 'contenido técnico'
        verbose_name_plural = 'contenidos técnicos'
        ordering = ['order', 'pk']
    def __str__(self):
        return f'{self.section.title} · {self.title}'
    def save(self, *args, **kwargs):
        if self.image and getattr(self.image, '_committed', True) is False:
            self.image = optimize_uploaded_image(self.image, max_dimension=800, quality=84)
        super().save(*args, **kwargs)
