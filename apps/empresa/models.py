from apps.core.seo_fields import PageSEOFields
from django.db import models
from apps.core.image_utils import optimize_uploaded_image
from apps.core.models import SingletonModel, TimeStampedModel
from apps.core.validators import image_validators

ICON_HELP = ('Clase de icono incluida en la plantilla (Bootstrap Icons, Font Awesome o Line Icons), por ejemplo "bi bi-shield-check".')

class AboutPage(PageSEOFields, SingletonModel, TimeStampedModel):
    """Contenido administrable de la página Quiénes somos, respetando la maqueta Crafto existente."""
    page_title = models.CharField('título de página', max_length=80, default='Nosotros')
    intro = models.TextField('introducción', max_length=300, help_text='Frase principal de la cabecera de Nosotros y del bloque "Sobre GRAVIOR" del inicio.')
    company_description = models.TextField('descripción de la empresa', help_text='Qué es y qué hace GRAVIOR. También se reutiliza en el inicio.')
    main_image = models.ImageField('imagen principal', upload_to='about/', blank=True, validators=image_validators(5), help_text='Opcional. Si no se carga se usa la imagen estática. JPG, JPEG, PNG o WebP; se convierte a WebP. Recomendado: 1920 × 980 px, máx. 5 MB.')
    vision_section_label = models.CharField('etiqueta de la sección', max_length=80, default='Nuestra visión')
    value_proposition = models.TextField('propuesta de valor')
    vision = models.TextField('visión', blank=True)
    secondary_image = models.ImageField('imagen secundaria', upload_to='about/', blank=True, validators=image_validators(3), help_text='Opcional. Si no se carga se usa la imagen estática. JPG, JPEG, PNG o WebP; se convierte a WebP. Recomendado: 578 × 649 px, máx. 3 MB.')
    solutions_button_text = models.CharField('texto del botón de soluciones', max_length=80, default='Conoce nuestras soluciones')
    video_button_text = models.CharField('texto del botón de instalaciones', max_length=80, default='Conoce nuestras instalaciones')
    corporate_video_url = models.URLField('video corporativo', max_length=500, blank=True, help_text='Opcional. Enlace de YouTube o Vimeo. Si se deja vacío, el botón dirige a Instalaciones.')
    purpose = models.TextField('propósito', blank=True)
    work_title = models.CharField('título de Lo que hacemos', max_length=100, default='Lo que hacemos')
    work_description = models.TextField('descripción de Lo que hacemos', max_length=300, default='Soluciones pensadas para acompañar la producción avícola de forma integral.')
    why_label = models.CharField('etiqueta de Por qué GRAVIOR', max_length=100, default='¿Por qué GRAVIOR?')
    why_title = models.CharField('título de Por qué GRAVIOR', max_length=160, default='Decisiones técnicas con visión productiva')
    client_commitment = models.TextField('compromiso con clientes', blank=True)
    why_image = models.ImageField('imagen de Por qué GRAVIOR', upload_to='about/', blank=True, validators=image_validators(3), help_text='Opcional. Si no se carga se usa la imagen estática. JPG, JPEG, PNG o WebP; se convierte a WebP. Recomendado: 306 × 616 px, máx. 3 MB.')
    team_title = models.CharField('mensaje del bloque de equipo', max_length=180, default='Conocimiento aplicado para acompañar el desarrollo avícola')
    team_button_text = models.CharField('texto del botón de equipo', max_length=100, default='Conoce nuestro equipo técnico')
    team_banner_image = models.ImageField('banner del equipo', upload_to='about/', blank=True, validators=image_validators(5), help_text='Opcional. Si no se carga se usa la imagen estática. JPG, JPEG, PNG o WebP; se convierte a WebP. Recomendado: 1920 × 793 px, máx. 5 MB.')
    seo_title = models.CharField('título SEO', max_length=70, blank=True, help_text='Si se deja vacío se usa el de la configuración general.')
    seo_description = models.TextField('descripción SEO', max_length=300, blank=True, help_text='Si se deja vacía se usa la de la configuración general.')
    class Meta:
        verbose_name = 'quiénes somos'
        verbose_name_plural = 'quiénes somos'
    def __str__(self):
        return self.page_title
    def save(self, *args, **kwargs):
        image_settings = {
            'main_image': (2200, 84),
            'secondary_image': (1400, 84),
            'why_image': (1400, 84),
            'team_banner_image': (2200, 84),
        }
        for field_name, (max_dimension, quality) in image_settings.items():
            image = getattr(self, field_name)
            if image and getattr(image, '_committed', True) is False:
                setattr(self, field_name, optimize_uploaded_image(image, max_dimension=max_dimension, quality=quality))
        super().save(*args, **kwargs)

class CorporateValue(TimeStampedModel):
    name = models.CharField('nombre', max_length=80)
    description = models.TextField('descripción', max_length=300)
    icon_class = models.CharField('clase del icono', max_length=100, blank=True, help_text=ICON_HELP)
    image = models.ImageField('imagen', upload_to='about/values/', blank=True, validators=image_validators(2), help_text='Opcional. Si no se carga se usa la imagen estática. JPG, JPEG, PNG o WebP; se convierte a WebP. Recomendado: 600 × 440 px, máx. 2 MB.')
    order = models.PositiveIntegerField('orden', default=0)
    is_active = models.BooleanField('activo', default=True)
    class Meta:
        verbose_name = 'elemento de Lo que hacemos'
        verbose_name_plural = 'Lo que hacemos'
        ordering = ['order', 'pk']
    def __str__(self):
        return self.name
    def save(self, *args, **kwargs):
        if self.image and getattr(self.image, '_committed', True) is False:
            self.image = optimize_uploaded_image(self.image, max_dimension=1200, quality=82)
        super().save(*args, **kwargs)
