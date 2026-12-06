import re
from urllib.parse import quote

from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator, validate_email
from django.db import models

from .validators import (
    MaxFileSizeValidator,
    image_validators,
    validate_favicon_extension,
    validate_link,
    validate_phone,
)


def validate_contact_recipients(value):
    for address in re.split(r'[,;\n]+', value or ''):
        if address.strip():
            validate_email(address.strip())


class TimeStampedModel(models.Model):
    """Trazabilidad administrativa común (sección 5 del documento de arquitectura)."""

    created_at = models.DateTimeField('creado', auto_now_add=True)
    updated_at = models.DateTimeField('actualizado', auto_now=True)

    class Meta:
        abstract = True


class SingletonModel(models.Model):
    """Modelo del que debe existir una sola instancia (sección 21.1)."""

    class Meta:
        abstract = True

    def clean(self):
        super().clean()
        if not self.pk and type(self).objects.exists():
            raise ValidationError(f'Ya existe un registro de {self._meta.verbose_name}; edita el existente.')

    @classmethod
    def get_current(cls):
        return cls.objects.first()


class SiteConfiguration(SingletonModel, TimeStampedModel):
    """Singleton con la identidad y los datos corporativos del sitio."""

    company_name = models.CharField('nombre comercial', max_length=120)
    legal_name = models.CharField('razón social', max_length=200, blank=True,
                                  help_text='Solo si se decide publicarla.')
    logo = models.ImageField(
        'logo principal', upload_to='site/', validators=image_validators(1),
        help_text='PNG con fondo transparente para fondos claros. Recomendado: 164 × 43 px (o el doble para pantallas retina). Máx. 1 MB.')
    logo_white = models.ImageField(
        'logo para fondos oscuros', upload_to='site/', blank=True, validators=image_validators(1),
        help_text='Versión clara del logo para el menú lateral y el pie de página. Mismas medidas que el logo principal.')
    isotype = models.ImageField(
        'isotipo', upload_to='site/', blank=True, validators=image_validators(1),
        help_text='Elemento gráfico de la marca. PNG cuadrado, recomendado 512 × 512 px.')
    favicon = models.ImageField(
        'favicon', upload_to='site/', blank=True,
        validators=[validate_favicon_extension, MaxFileSizeValidator(0.5)],
        help_text='Icono de la pestaña del navegador. PNG o ICO cuadrado de 32 × 32 o 64 × 64 px.')
    short_description = models.TextField(
        'descripción corporativa breve',
        help_text='Una o dos frases sobre qué es GRAVIOR.')
    phone = models.CharField('teléfono principal', max_length=30, blank=True, validators=[validate_phone])
    whatsapp_number = models.CharField(
        'número de WhatsApp', max_length=30, validators=[validate_phone],
        help_text='Con código de país, por ejemplo +593 99 000 0000.')
    whatsapp_message = models.CharField(
        'mensaje inicial de WhatsApp', max_length=200, blank=True,
        help_text='Texto que aparece escrito al abrir el chat.')
    whatsapp_enabled = models.BooleanField('mostrar botón de WhatsApp', default=True)
    # CG-WA-01 | WhatsApp por departamento
    whatsapp_sales_number = models.CharField(
        'WhatsApp · Ventas', max_length=30, blank=True,
        validators=[validate_phone]
    )
    whatsapp_general_image = models.ImageField(
        'Imagen de WhatsApp · Información general', upload_to='site/whatsapp/', blank=True,
        help_text='CO-02 · Contacto. Si queda vacía, utiliza el respaldo STATIC gravior/contact/contacto.webp.'
    )
    whatsapp_sales_message = models.CharField(
        'Mensaje predeterminado · Ventas', max_length=500, blank=True
    )
    whatsapp_sales_image = models.ImageField(
        'Imagen de WhatsApp · Ventas', upload_to='site/whatsapp/', blank=True,
        help_text='CO-02 · Contacto. Si queda vacía, utiliza el respaldo STATIC gravior/contact/contacto.webp.'
    )
    whatsapp_administration_number = models.CharField(
        'WhatsApp · Administración', max_length=30, blank=True,
        validators=[validate_phone]
    )
    whatsapp_administration_message = models.CharField(
        'Mensaje predeterminado · Administración', max_length=500, blank=True
    )
    whatsapp_administration_image = models.ImageField(
        'Imagen de WhatsApp · Administración', upload_to='site/whatsapp/', blank=True,
        help_text='CO-02 · Contacto. Si queda vacía, utiliza el respaldo STATIC gravior/contact/contacto.webp.'
    )
    whatsapp_logistics_number = models.CharField(
        'WhatsApp · Logística', max_length=30, blank=True,
        validators=[validate_phone]
    )
    whatsapp_logistics_message = models.CharField(
        'Mensaje predeterminado · Logística', max_length=500, blank=True
    )
    whatsapp_logistics_image = models.ImageField(
        'Imagen de WhatsApp · Logística', upload_to='site/whatsapp/', blank=True,
        help_text='CO-02 · Contacto. Si queda vacía, utiliza el respaldo STATIC gravior/contact/contacto.webp.'
    )
    whatsapp_distribution_number = models.CharField(
        'WhatsApp · Distribución', max_length=30, blank=True,
        validators=[validate_phone]
    )
    whatsapp_distribution_message = models.CharField(
        'Mensaje predeterminado · Distribución', max_length=500, blank=True
    )
    whatsapp_distribution_image = models.ImageField(
        'Imagen de WhatsApp · Distribución', upload_to='site/whatsapp/', blank=True,
        help_text='CO-02 · Contacto. Si queda vacía, utiliza el respaldo STATIC gravior/contact/contacto.webp.'
    )
    # CO-02 | Pestañas de Contacto: una sola fuente de configuración (CG).
    # CO-02 | Botones independientes por departamento; no duplican WhatsApp.
    # CG-03 usa el teléfono general existente (phone); los demás tienen teléfono propio.
    contact_informacion_show_whatsapp = models.BooleanField('CO-02 · Mostrar botón WhatsApp · Información general', default=True)
    contact_informacion_show_phone = models.BooleanField('CO-02 · Mostrar botón Llamar · Información general', default=True)
    contact_ventas_phone = models.CharField('Teléfono para llamadas · Ventas', max_length=30, blank=True, validators=[validate_phone], help_text='CO-02 · Llamadas directas de Ventas. Independiente del número WhatsApp.')
    contact_ventas_show_whatsapp = models.BooleanField('CO-02 · Mostrar botón WhatsApp · Ventas', default=True)
    contact_ventas_show_phone = models.BooleanField('CO-02 · Mostrar botón Llamar · Ventas', default=True)
    contact_administracion_phone = models.CharField('Teléfono para llamadas · Administración', max_length=30, blank=True, validators=[validate_phone], help_text='CO-02 · Llamadas directas de Administración. Independiente del número WhatsApp.')
    contact_administracion_show_whatsapp = models.BooleanField('CO-02 · Mostrar botón WhatsApp · Administración', default=True)
    contact_administracion_show_phone = models.BooleanField('CO-02 · Mostrar botón Llamar · Administración', default=True)
    contact_logistica_phone = models.CharField('Teléfono para llamadas · Logística', max_length=30, blank=True, validators=[validate_phone], help_text='CO-02 · Llamadas directas de Logística. Independiente del número WhatsApp.')
    contact_logistica_show_whatsapp = models.BooleanField('CO-02 · Mostrar botón WhatsApp · Logística', default=True)
    contact_logistica_show_phone = models.BooleanField('CO-02 · Mostrar botón Llamar · Logística', default=True)
    contact_distribucion_phone = models.CharField('Teléfono para llamadas · Distribución', max_length=30, blank=True, validators=[validate_phone], help_text='CO-02 · Llamadas directas de Distribución. Independiente del número WhatsApp.')
    contact_distribucion_show_whatsapp = models.BooleanField('CO-02 · Mostrar botón WhatsApp · Distribución', default=True)
    contact_distribucion_show_phone = models.BooleanField('CO-02 · Mostrar botón Llamar · Distribución', default=True)
    contact_informacion_heading = models.CharField('CO-02 · Título Información general', max_length=140, blank=True, default='Atención e información general')
    contact_informacion_description = models.TextField('CO-02 · Descripción Información general', max_length=500, blank=True, default='Estamos disponibles para atender consultas generales y orientar sus solicitudes.')
    contact_informacion_enabled = models.BooleanField('CO-02 · Mostrar Información general', default=True)
    contact_ventas_heading = models.CharField('CO-02 · Título Ventas', max_length=140, blank=True, default='Asesoría comercial y productos')
    contact_ventas_description = models.TextField('CO-02 · Descripción Ventas', max_length=500, blank=True, default='Información sobre productos avícolas, líneas genéticas y disponibilidad.')
    contact_ventas_enabled = models.BooleanField('CO-02 · Mostrar Ventas', default=True)
    contact_administracion_heading = models.CharField('CO-02 · Título Administración', max_length=140, blank=True, default='Gestiones administrativas')
    contact_administracion_description = models.TextField('CO-02 · Descripción Administración', max_length=500, blank=True, default='Consultas relacionadas con pagos, facturación y documentación.')
    contact_administracion_enabled = models.BooleanField('CO-02 · Mostrar Administración', default=True)
    contact_logistica_heading = models.CharField('CO-02 · Título Logística', max_length=140, blank=True, default='Coordinación logística')
    contact_logistica_description = models.TextField('CO-02 · Descripción Logística', max_length=500, blank=True, default='Coordinación de pedidos, transporte y procesos logísticos.')
    contact_logistica_enabled = models.BooleanField('CO-02 · Mostrar Logística', default=True)
    contact_distribucion_heading = models.CharField('CO-02 · Título Distribución', max_length=140, blank=True, default='Entregas y distribución')
    contact_distribucion_description = models.TextField('CO-02 · Descripción Distribución', max_length=500, blank=True, default='Información sobre entregas, rutas y seguimiento de distribución.')
    contact_distribucion_enabled = models.BooleanField('CO-02 · Mostrar Distribución', default=True)
    contact_legacy_archive = models.JSONField('Respaldo interno de canales anteriores', default=list, blank=True, editable=False)
    main_email = models.EmailField('correo general', blank=True)
    contact_email_enabled = models.BooleanField('habilitar envíos de contacto', default=True)
    contact_sender_name = models.CharField('nombre del remitente', max_length=100, default='GRAVIOR - Sitio web', validators=[RegexValidator(r'^[^\r\n]+\Z', 'No se permiten saltos de línea.')])
    contact_recipient_email = models.EmailField('destinatario principal', blank=True, help_text='Si queda vacío, se utiliza el destinatario predeterminado del servidor.')
    contact_extra_recipients = models.TextField('destinatarios adicionales', blank=True, max_length=2000, validators=[validate_contact_recipients], help_text='Separe las direcciones por comas, punto y coma o saltos de línea.')
    contact_subject_prefix = models.CharField('prefijo del asunto', max_length=80, default='[GRAVIOR WEB]', validators=[RegexValidator(r'^[^\r\n]+\Z', 'No se permiten saltos de línea.')])
    address = models.CharField('dirección', max_length=255, blank=True,
                               help_text='Solo si es publicable.')
    city = models.CharField('ciudad', max_length=100, blank=True)
    province = models.CharField('provincia', max_length=100, blank=True)
    country = models.CharField('país', max_length=100, blank=True)
    business_hours = models.CharField('horario de atención', max_length=200, blank=True)
    google_maps_url = models.URLField(
        'enlace a Google Maps',
        max_length=500,
        blank=True,
        help_text='Enlace público o compartido de Google Maps, por ejemplo https://maps.app.goo.gl/...')
    google_maps_embed_url = models.URLField(
        'enlace del mapa embebido',
        max_length=2000,
        blank=True,
        help_text='Pegue únicamente la URL src del iframe de Google Maps: https://www.google.com/maps/embed?pb=...')
    copyright_text = models.CharField(
        'texto de copyright', max_length=200,
        help_text='Se muestra en el pie de página antes del nombre comercial, por ejemplo "Copyright 2026".')
    default_seo_title = models.CharField(
        'título SEO general', max_length=70, blank=True,
        help_text='Título por defecto de las páginas (máx. 70 caracteres).')
    default_seo_description = models.TextField(
        'descripción SEO general', max_length=300, blank=True,
        help_text='Descripción por defecto para buscadores (ideal 150–160 caracteres).')

    class Meta:
        verbose_name = 'configuración general'
        verbose_name_plural = 'configuración general'

    def __str__(self):
        return self.company_name

    @staticmethod
    def _digits(value):
        return re.sub(r'\D', '', value or '')

    @property
    def phone_link(self):
        digits = self._digits(self.phone)
        if not digits:
            return ''
        return '+' + digits if self.phone.strip().startswith('+') else digits

    @property
    def whatsapp_url(self):
        """URL de wa.me solo si el botón está activo y hay número."""
        return self.whatsapp_link()

    def whatsapp_link(self, subject=''):
        """URL de wa.me con el mensaje inicial y, opcionalmente, el tema de la consulta (p. ej. un producto)."""
        digits = self._digits(self.whatsapp_number)
        if not (self.whatsapp_enabled and digits):
            return ''
        message = ' – '.join(part for part in (self.whatsapp_message, subject) if part)
        url = f'https://wa.me/{digits}'
        if message:
            url += f'?text={quote(message)}'
        return url

    # CG-WA-02 | Mensajes y WhatsApp por departamento
    def whatsapp_department_url(self, department='ventas', *, seccion='Contacto', producto='', linea='', referencia=''):
        """Enlace a WhatsApp del departamento con contexto de la pagina y producto."""
        from apps.equipo.contact_channels import department_queryset, resolve_department
        record = department_queryset().filter(slug=department).first()
        if record:
            if not record.is_active:
                return ''
            channel = resolve_department(record, self)
            number, label, template = channel.whatsapp_number, channel.name, channel.whatsapp_message
            if producto and not (record.show_in_contact and record.show_whatsapp):
                number = record.whatsapp
        else:
            # Compatibilidad para Productos si todavía no hay un departamento configurado.
            if department != 'ventas':
                return ''
            number, label, template = self.whatsapp_number, 'Ventas', ''
        if not number and producto:
            number = self.whatsapp_number
        return self.build_department_whatsapp_url(number, label, template, seccion=seccion, producto=producto, linea=linea, referencia=referencia)

    def build_department_whatsapp_url(self, number, label, template='', *, seccion='Contacto', producto='', linea='', referencia=''):
        """Construye el enlace sin sustituir el número por otro departamento."""
        digits = self._digits(number)
        if not self.whatsapp_enabled or not digits:
            return ''

        seccion = str(seccion or 'Contacto')
        producto = str(producto or '')
        linea = str(linea or '')
        referencia = str(referencia or '')
        values = {
            'departamento': label,
            'seccion': seccion,
            'producto': producto,
            'linea': linea,
            'referencia': referencia,
        }
        template = (template or '').strip()
        if template:
            try:
                message = template.format_map(values)
            except (KeyError, ValueError, AttributeError, IndexError):
                message = ''
        else:
            message = ''
        if not message:
            if producto:
                message = f'Hola, quisiera información sobre el producto {producto}.'
                if linea:
                    message += f' Línea genética: {linea}.'
                if referencia:
                    message += f' Referencia: {referencia}.'
                message += f' Consulta desde {seccion}. ¿Podrían indicarme disponibilidad, precio y condiciones de entrega? Gracias.'
            else:
                message = f'Hola, quisiera comunicarme con {label} de GRAVIOR desde la sección {seccion}.'
        else:
            # Si el mensaje administrable no contiene estas variables, se añade el contexto relevante.
            if producto and '{producto}' not in template:
                message += f' Producto: {producto}.'
            if linea and '{linea}' not in template:
                message += f' Línea genética: {linea}.'
            if referencia and '{referencia}' not in template:
                message += f' Referencia: {referencia}.'
            if '{seccion}' not in template:
                message += f' Sección: {seccion}.'
        return f'https://wa.me/{digits}?text={quote(message)}'

    @property
    def location_text(self):
        return ', '.join(part for part in (self.address, self.city, self.province, self.country) if part)


class CorporateEmail(TimeStampedModel):
    class EmailType(models.TextChoices):
        INFO = 'info', 'Información'
        COMMERCIAL = 'comercial', 'Comercial'
        SALES = 'ventas', 'Ventas'
        ADMIN = 'administracion', 'Administración'
        OTHER = 'otro', 'Otro'

    label = models.CharField('etiqueta', max_length=60,
                             help_text='Ej.: Información, Comercial, Ventas, Administración.')
    email = models.EmailField('correo')
    email_type = models.CharField('tipo', max_length=20, choices=EmailType.choices, blank=True,
                                  help_text='Clasificación interna.')
    order = models.PositiveIntegerField('orden', default=0)
    is_active = models.BooleanField('activo', default=True)

    class Meta:
        verbose_name = 'correo corporativo'
        verbose_name_plural = 'correos corporativos'
        ordering = ['order', 'pk']

    def __str__(self):
        return f'{self.label} <{self.email}>'


class SocialNetwork(TimeStampedModel):
    name = models.CharField('nombre', max_length=60)
    icon_class = models.CharField(
        'clase del icono', max_length=100, blank=True,
        help_text='Icono de Font Awesome incluido en la plantilla, por ejemplo "fa-brands fa-facebook-f", '
                  '"fa-brands fa-instagram", "fa-brands fa-linkedin-in", "fa-brands fa-youtube".')
    url = models.URLField('URL oficial', max_length=500)
    order = models.PositiveIntegerField('orden', default=0)
    is_active = models.BooleanField('activo', default=True)

    class Meta:
        verbose_name = 'red social'
        verbose_name_plural = 'redes sociales'
        ordering = ['order', 'pk']

    def __str__(self):
        return self.name


class CallToAction(TimeStampedModel):
    code = models.SlugField(
        'identificador', max_length=60, unique=True,
        help_text='Lo usa la plantilla para ubicar el llamado: header_contact (botón del encabezado), '
                  'home_process (sección de proceso del inicio), about_contact (Nosotros). '
                  'No lo cambies salvo indicación del equipo técnico.')
    title = models.CharField('título', max_length=150)
    text = models.TextField('texto de apoyo', blank=True)
    button_text = models.CharField('texto del botón', max_length=60,
                                   help_text='Ej.: Hablar con un asesor.')
    button_url = models.CharField('enlace del botón', max_length=500, validators=[validate_link],
                                  help_text='Ruta interna (/contacto/) o enlace completo (https://, mailto:, tel:).')
    image = models.ImageField('imagen', upload_to='site/cta/', blank=True, validators=image_validators(2),
                              help_text='Opcional. JPG o PNG, máx. 2 MB.')
    is_active = models.BooleanField('activo', default=True)

    class Meta:
        verbose_name = 'llamado a la acción'
        verbose_name_plural = 'llamados a la acción'
        ordering = ['code']

    def __str__(self):
        return f'{self.title} ({self.code})'


def unique_slug(instance, value, field_name='slug', max_length=None):
    """Slug único a partir de `value`; agrega -2, -3… si ya existe en el modelo."""
    from django.utils.text import slugify
    max_length = max_length or instance._meta.get_field(field_name).max_length
    base = (slugify(value) or 'item')[:max_length]
    slug, n = base, 2
    queryset = type(instance).objects.exclude(pk=instance.pk)
    while queryset.filter(**{field_name: slug}).exists():
        suffix = f'-{n}'
        slug = f'{base[:max_length - len(suffix)]}{suffix}'
        n += 1
    return slug


class SlugFromNameMixin:
    """Genera el slug desde `slug_source` (por defecto `name`) solo si está vacío.

    El slug queda estable aunque luego se edite el nombre (sección 21.2).
    """

    slug_source = 'name'

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(self, getattr(self, self.slug_source))
        super().save(*args, **kwargs)
