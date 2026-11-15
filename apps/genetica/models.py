from apps.core.seo_fields import PageSEOFields
from django.db import models
from apps.core.image_utils import optimize_uploaded_image
from apps.core.models import SingletonModel, TimeStampedModel, unique_slug
from apps.core.validators import image_validators, pdf_validators, validate_link
ICON_HELP = ('Clase de icono incluida en la plantilla (Bootstrap Icons, Font Awesome o Line Icons), por ejemplo "bi bi-graph-up-arrow".')
class GeneticsPage(PageSEOFields, SingletonModel, TimeStampedModel):
    # GE-01-TXT-01 | Título cabecera
    page_title = models.CharField('título de página', max_length=80, default='Genética avícola')
    # GE-01-TXT-02 | Mensaje cabecera
    headline = models.CharField('mensaje principal', max_length=180, default='Potencial genético para una producción eficiente')
    # GE-01-IMG-01 | Imagen cabecera
    hero_image = models.ImageField('imagen de cabecera', upload_to='genetics/page/', blank=True, validators=image_validators(5), help_text='Puede subir JPG, JPEG, PNG o WebP. Se convierte automáticamente a WebP. Recomendado: 960 × 489 px, máx. 5 MB. Si se deja vacía se usa la imagen estática de respaldo.')
    # LEG-GE02-IMG-01 | Icono general heredado
    intro_icon = models.ImageField('icono del bloque introductorio', upload_to='genetics/page/', blank=True, validators=image_validators(1), help_text='Opcional. Recomendado: 48 × 34 px. Si se deja vacío se usa el recurso estático de respaldo.')
    # LEG-GE02-01 | Texto general heredado
    intro_text = models.CharField('texto introductorio', max_length=140, default='Genética respaldada por información técnica para acompañar decisiones de')
    # LEG-GE02-02 | Destacado general heredado
    intro_highlight = models.CharField('texto destacado introductorio', max_length=80, default='producción avícola.')
    # LEG-GE02-IMG-02 | Imagen general heredada
    intro_image = models.ImageField('imagen introductoria', upload_to='genetics/page/', blank=True, validators=image_validators(5), help_text='Puede subir JPG, JPEG, PNG o WebP. Se convierte automáticamente a WebP. Recomendado: 784 × 517 px, máx. 5 MB. Si se deja vacía se usa la imagen estática de respaldo.')
    # LEG-GE02-IND-01 | Etiqueta de documentos general
    counter_documents_label = models.CharField('etiqueta contador de documentos', max_length=80, default='Documentos técnicos')
    # LEG-GE02-IND-02 | Etiqueta de pestañas general
    counter_sections_label = models.CharField('etiqueta contador de áreas', max_length=80, default='Áreas técnicas')
    # LEG-GE06-01 | Insignia general anterior
    cta_badge = models.CharField('etiqueta del CTA final', max_length=40, default='Soporte técnico')
    # LEG-GE06-02 | Inicio CTA anterior
    cta_prefix = models.CharField('texto inicial del CTA', max_length=160, default='Consulta la documentación técnica y conoce más sobre')
    # LEG-GE06-03 | Destacado CTA anterior
    cta_highlight = models.CharField('texto destacado del CTA', max_length=80, default='Cobb500')
    # LEG-GE06-04 | Final CTA anterior
    cta_suffix = models.CharField('texto final del CTA', max_length=160, default='con el equipo de GRAVIOR.')
    # LEG-GE06-05 | URL CTA anterior
    cta_url = models.CharField('enlace del CTA', max_length=500, default='/contacto/', validators=[validate_link])
    # LEG-GE04-01 | Etiqueta de bloque anterior
    line_section_label = models.CharField('etiqueta sección Cobb500', max_length=80, default='Genética Cobb500')
    # LEG-GE04-02 | Título bloque anterior
    line_section_title = models.CharField('título sección Cobb500', max_length=180, default='Genética de alto valor para una producción eficiente')
    # LEG-GE04-03 | Botón principal anterior
    line_primary_button_text = models.CharField('texto botón principal', max_length=60, default='Solicitar información')
    # LEG-GE04-04 | URL botón principal anterior
    line_primary_button_url = models.CharField('enlace botón principal', max_length=500, default='/contacto/', validators=[validate_link])
    # LEG-GE04-05 | Botón secundario anterior
    line_secondary_button_text = models.CharField('texto botón secundario', max_length=60, default='Ver documentación')
    # LEG-GE04-06 | URL botón secundario anterior
    line_secondary_button_url = models.CharField('enlace botón secundario', max_length=500, default='#genetica-tecnica', validators=[validate_link])
    # LEG-GE04-07 | Valor destacado anterior
    line_support_value = models.CharField('valor destacado respaldo', max_length=80, default='Cobb500')
    # LEG-GE04-08 | Texto destacado anterior
    line_support_text = models.CharField('texto respaldo', max_length=160, default='genética respaldada por documentación y manejo técnico.')
    # LEG-GE05-01 | Título general anterior
    features_section_title = models.CharField('título sección características', max_length=120, default='Características de la genética')
    # LEG-GE05-02 | Descripción general anterior
    features_section_description = models.CharField('descripción sección características', max_length=220, default='Atributos técnicos que acompañan el potencial productivo de Cobb500.')
    # GE-04 retirada del HTML; el campo existente se conserva sin borrar datos.
    # LEG-GE04-IMG-01 | Decoración de sección anterior
    line_decoration_image = models.ImageField(
        'GE-04 · Imagen decorativa de la línea destacada',
        upload_to='genetics/page/decor/', blank=True, validators=image_validators(2),
        help_text='Opcional. Si se deja vacía, se utiliza genetics-decoration.webp de Crafto. JPG/PNG/WebP, máx. 2 MB.')
    # SEO-01 | Título SEO general
    seo_title = models.CharField('título SEO', max_length=70, blank=True)
    # SEO-02 | Descripción SEO general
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
        if self.line_decoration_image and getattr(self.line_decoration_image, '_committed', True) is False:
            self.line_decoration_image = optimize_uploaded_image(self.line_decoration_image, max_dimension=1400, quality=84)
        super().save(*args, **kwargs)
class GeneticLine(TimeStampedModel):
    # GL-01 | Nombre línea
    name = models.CharField('nombre comercial', max_length=120)
    # GL-02 | Identificador URL
    slug = models.SlugField('identificador para URL', max_length=140, unique=True, blank=True, help_text='Se genera automáticamente desde el nombre. Cámbialo solo si es necesario: es parte de la URL.')
    # GL-03 | Nombre marca
    brand_name = models.CharField('nombre de marca', max_length=80, blank=True)
    # GE-05-LOGO-01 | Logotipo marca para GE-05
    brand_logo = models.ImageField('logo de la marca', upload_to='genetics/brands/', blank=True, validators=image_validators(1), help_text='Solo logos autorizados por la marca. Puede subir PNG o WebP; se optimiza a WebP. Recomendado: aprox. 197 × 87 px, máx. 1 MB.')
    # GE-02-TXT-01 | Resumen de línea
    summary = models.TextField('resumen / título de características', max_length=300, help_text='Se muestra como título sobre las tarjetas de características.')
    # GL-04 | Descripción amplia
    description = models.TextField('descripción amplia')
    # GL-IMG-01 | Imagen principal general
    main_image = models.ImageField('imagen principal', upload_to='genetics/', blank=True, validators=image_validators(5), help_text='Puede subir JPG, JPEG, PNG o WebP. Se convierte automáticamente a WebP. Recomendado: 578 × 691 px, máx. 5 MB. Si se deja vacía se usa la imagen estática de respaldo.')
    # GE-05-IMG-01 | Fondo de tarjetas
    secondary_image = models.ImageField('fondo de tarjetas', upload_to='genetics/features/', blank=True, validators=image_validators(5), help_text='Una sola imagen de fondo reutilizada en las tarjetas de características. Recomendado: 600 × 672 px. Si se deja vacía se usa la imagen estática de respaldo.')
    # GE-02 | Introducción independiente para cada línea genética (COBB500, Ross, etc.)
    # GE-02-IMG-01 | Icono introducción
    intro_icon = models.ImageField('GE-02 · Icono de introducción', upload_to='genetics/lines/intro/icons/', blank=True, validators=image_validators(1), help_text='Opcional. Icono de esta línea, recomendado 48 × 34 px. JPG/PNG/WebP; se convierte a WebP.')
    # GE-02-TXT-02 | Texto introducción
    intro_text = models.CharField('GE-02 · Texto introductorio', max_length=140, blank=True, help_text='Texto que aparece antes del destacado. Si se deja vacío se utiliza un texto neutral. COBB puede conservar el texto antiguo como respaldo.')
    # GE-02-TXT-03 | Texto destacado
    intro_highlight = models.CharField('GE-02 · Texto destacado', max_length=80, blank=True, help_text='Ej.: Cobb500 o Ross 308. Si está vacío se utiliza el nombre de la línea; COBB puede conservar el texto anterior.')
    # GE-02-IMG-02 | Imagen introducción
    intro_image = models.ImageField('GE-02 · Imagen principal de introducción', upload_to='genetics/lines/intro/', blank=True, validators=image_validators(5), help_text='Opcional. Imagen por línea genética, recomendado 784 × 517 px, máx. 5 MB. Si no se carga, se utiliza una imagen de respaldo.')
    # GE-02-IND-01 | Indicador documentos
    counter_documents_label = models.CharField('GE-02 · Etiqueta contador de documentos', max_length=80, default='Documentos técnicos')
    # GE-02-IND-02 | Indicador pestañas
    counter_sections_label = models.CharField('GE-02 · Etiqueta contador de pestañas', max_length=80, default='Áreas técnicas')
    # GE-05 | Títulos de las tarjetas de características vinculadas a ESTA línea genética.
    # GE-05-TXT-01 | Título características
    features_section_title = models.CharField('GE-05 · Título de características', max_length=120, blank=True, help_text='Opcional. Si está vacío se genera automáticamente para esta línea.')
    # GE-05-TXT-02 | Descripción características
    features_section_description = models.CharField('GE-05 · Descripción de características', max_length=220, blank=True, help_text='Opcional. Texto encima de las tarjetas de esta línea genética.')
    # GE-06 | Llamado a la acción exclusivo de ESTA línea (antes era global en GeneticsPage).
    # GE-06-TXT-01 | Insignia CTA
    cta_badge = models.CharField('GE-06 · Etiqueta CTA', max_length=40, blank=True, help_text='Opcional. Ej.: Soporte técnico.')
    # GE-06-TXT-02 | Texto inicio CTA
    cta_prefix = models.CharField('GE-06 · Texto inicial', max_length=160, blank=True, help_text='Opcional. Texto antes del enlace.')
    # GE-06-TXT-03 | Texto enlace CTA
    cta_highlight = models.CharField('GE-06 · Texto del enlace', max_length=80, blank=True, help_text='Opcional. Si está vacío se utiliza el nombre de esta línea.')
    # GE-06-TXT-04 | Texto final CTA
    cta_suffix = models.CharField('GE-06 · Texto final', max_length=160, blank=True, help_text='Opcional. Texto después del enlace.')
    # GE-06-URL-01 | URL CTA
    cta_url = models.CharField('GE-06 · URL del enlace', max_length=500, blank=True, validators=[validate_link], help_text='Opcional. Si está vacío se utiliza el enlace general de contacto.')
    # GL-05 | Aplicación y respaldo
    application = models.TextField('aplicación / respaldo', blank=True, help_text='Texto breve que aparece junto al logo de la marca al final del bloque principal.')
    # PUB-01 | Destacar Inicio
    is_featured = models.BooleanField('destacar en Inicio', default=False)
    # PUB-02 | Orden
    order = models.PositiveIntegerField('orden', default=0)
    # PUB-03 | Activación
    is_active = models.BooleanField('activo', default=True)
    # SEO-01 | Título SEO línea
    seo_title = models.CharField('título SEO', max_length=70, blank=True)
    # SEO-02 | Descripción SEO línea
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
        if self.intro_icon and getattr(self.intro_icon, '_committed', True) is False:
            self.intro_icon = optimize_uploaded_image(self.intro_icon, max_dimension=300, quality=90)
        if self.intro_image and getattr(self.intro_image, '_committed', True) is False:
            self.intro_image = optimize_uploaded_image(self.intro_image, max_dimension=1800, quality=84)
        if self.main_image and getattr(self.main_image, '_committed', True) is False:
            self.main_image = optimize_uploaded_image(self.main_image, max_dimension=1800, quality=84)
        if self.secondary_image and getattr(self.secondary_image, '_committed', True) is False:
            self.secondary_image = optimize_uploaded_image(self.secondary_image, max_dimension=1400, quality=82)
        super().save(*args, **kwargs)
class GeneticFeature(TimeStampedModel):
    # GE-05-REF-01 | Línea propietaria
    genetic_line = models.ForeignKey(GeneticLine, on_delete=models.CASCADE, related_name='features', verbose_name='línea genética')
    # GE-05-TAR-01 | Título tarjeta
    title = models.CharField('título', max_length=80, help_text='Ej.: Eficiencia productiva, Uniformidad, Robustez.')
    # GE-05-TAR-02 | Descripción tarjeta
    description = models.TextField('descripción', max_length=300, help_text='Texto técnico breve respaldado por documentación autorizada.')
    # LEG-GE05-ICON-CLS | Clase icono oculto en admin
    icon_class = models.CharField('clase del icono', max_length=100, blank=True, help_text=ICON_HELP)
    # LEG-GE05-BANNER-IMG | Imagen banner oculta en admin
    image = models.ImageField('imagen del banner', upload_to='genetics/features/', blank=True, validators=image_validators(5), help_text='Opcional. Recomendado: 600 × 672 px. Si se deja vacía se usa la imagen secundaria de la línea genética o el fallback estático.')
    # LEG-GE05-ICON-IMG | Imagen icono oculta en admin
    icon_image = models.ImageField('icono gráfico', upload_to='genetics/features/icons/', blank=True, validators=image_validators(1), help_text='Opcional. Recomendado: 108 × 102 px. Si se deja vacío se usa el fallback estático.')
    # GE-05-URL-01 | Enlace tarjeta
    link_url = models.CharField('enlace del banner', max_length=500, default='#genetica-tecnica', validators=[validate_link])
    # GE-05-PUB-01 | Orden
    order = models.PositiveIntegerField('orden', default=0)
    # GE-05-PUB-02 | Activo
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
    # GE-03-DOC-01 | Línea propietaria
    genetic_line = models.ForeignKey(GeneticLine, on_delete=models.PROTECT, related_name='documents', verbose_name='línea genética')
    # GE-03-DOC-02 | Título documento
    title = models.CharField('título del documento', max_length=180)
    # GE-03-DOC-03 | Tipo documento
    document_type = models.CharField('tipo', max_length=20, choices=DocumentType.choices)
    # GE-03-DOC-04 | Archivo PDF
    file = models.FileField('archivo PDF', upload_to='genetics/documents/', validators=pdf_validators(10), help_text='PDF técnico autorizado para consulta o distribución. Máx. 10 MB.')
    # GE-03-DOC-05 | Orden
    order = models.PositiveIntegerField('orden', default=0)
    # GE-03-DOC-06 | Activo
    is_active = models.BooleanField('activo', default=True)
    class Meta:
        verbose_name = 'documento técnico'
        verbose_name_plural = 'documentos técnicos'
        ordering = ['order', 'pk']
    def __str__(self):
        return self.title
class GeneticTechnicalSection(TimeStampedModel):
    # GE-03-TAB-01 | Nombre pestaña
    title = models.CharField('nombre de la pestaña', max_length=50)
    # GE-03-TAB-02 | Identificador
    slug = models.SlugField('identificador', max_length=70, unique=True, blank=True)
    # GE-03-TAB-03 | Línea propietaria
    genetic_line = models.ForeignKey(GeneticLine, on_delete=models.SET_NULL, related_name='technical_sections', verbose_name='línea genética', blank=True, null=True)
    # GE-03-TAB-04 | Orden
    order = models.PositiveIntegerField('orden', default=0)
    # GE-03-TAB-05 | Activo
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
    # GE-03-FIC-01 | Pestaña
    section = models.ForeignKey(GeneticTechnicalSection, on_delete=models.CASCADE, related_name='items', verbose_name='pestaña técnica')
    # GE-03-FIC-02 | Etiqueta lateral
    label = models.CharField('etiqueta lateral', max_length=40, help_text='Texto que ocupa el espacio donde la plantilla original mostraba el horario.')
    # GE-03-FIC-03 | Título ficha
    title = models.CharField('título', max_length=140)
    # GE-03-FIC-04 | Insignia
    badge_text = models.CharField('etiqueta superior de la ficha', max_length=30, default='COBB')
    # GE-03-FIC-05 | Fuente
    source_name = models.CharField('fuente / nombre', max_length=120, default='Cobb')
    # GE-03-FIC-06 | Tipo información
    source_role = models.CharField('tipo de contenido', max_length=100, default='Información técnica')
    # GE-03-IMG-01 | Imagen técnica
    image = models.ImageField('imagen de la ficha', upload_to='genetics/topics/', blank=True, validators=image_validators(2), help_text='Opcional. Recomendado: 210 × 210 px. Si se deja vacía se usa una imagen estática de respaldo.')
    # GE-03-FIC-07 | Descripción
    description = models.TextField('descripción', max_length=900)
    # GE-03-FIC-08 | PDF relacionado
    document = models.ForeignKey(GeneticDocument, on_delete=models.SET_NULL, related_name='technical_items', verbose_name='documento relacionado', blank=True, null=True, help_text='Opcional. Si se selecciona, la ficha permite abrir el PDF asociado.')
    # GE-03-FIC-09 | Orden
    order = models.PositiveIntegerField('orden', default=0)
    # GE-03-FIC-10 | Activo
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
