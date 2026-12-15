from django import forms
from django.contrib import admin
from django.core.exceptions import PermissionDenied, ValidationError
from apps.core.models import CallToAction
from apps.core.admin_utils import image_preview
from .models import Differential, HeroSlide, ProcessStep, Statistic
@admin.register(HeroSlide)
class HeroSlideAdmin(admin.ModelAdmin):
    list_display = ('desktop_preview', 'title', 'highlight_text', 'order', 'is_active')
    list_display_links = ('desktop_preview', 'title')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('title', 'eyebrow', 'highlight_text', 'description')
    readonly_fields = ('desktop_preview',)
    fieldsets = (
        ('IN-01 · Slider principal — Textos', {'description': 'Portada del Inicio: cambia estos campos para actualizar los textos del slide.', 'fields': ('highlight_text', 'eyebrow', 'title', 'description')}),
        ('IN-01 · Slider — Imagen de Media', {'description': 'Imagen administrable que aparece en la portada. No es un archivo static.', 'fields': (('desktop_image', 'desktop_preview'),)}),
        ('IN-01 · Slider — Botones y video', {'fields': (('primary_button_text', 'primary_button_url'), ('secondary_button_text', 'secondary_button_url'), 'video_url')}),
        ('IN-01 · Slider — Orden y publicación', {'fields': ('order', 'is_active')}),
    )
    @admin.display(description='vista previa')
    def desktop_preview(self, obj):
        return image_preview(obj.desktop_image, height=90)
@admin.register(Differential)
class DifferentialAdmin(admin.ModelAdmin):
    list_display = ('title', 'icon_class', 'image_preview', 'show_home', 'show_about', 'order', 'is_active')
    list_editable = ('show_home', 'show_about', 'order', 'is_active')
    list_filter = ('is_active', 'show_home', 'show_about')
    search_fields = ('title', 'description')
    readonly_fields = ('image_preview',)
    fieldsets = (
        ('IN-04 · Inicio / NO-05 · Nosotros — Contenido', {
            'description': 'Mismos datos para las tarjetas de Inicio y el acordeón de Nosotros.',
            'fields': ('title', 'description', 'icon_class', ('image', 'image_preview')),
        }),
        ('Dónde mostrar y orden', {
            'description': 'show_home controla IN-04; show_about controla NO-05. La imagen reemplaza al icono en Inicio.',
            'fields': (('show_home', 'show_about'), 'order', 'is_active'),
        }),
    )
    @admin.display(description='imagen')
    def image_preview(self, obj):
        return image_preview(obj.image, height=40)
@admin.register(Statistic)
class StatisticAdmin(admin.ModelAdmin):
    list_display = ('title', 'formatted_value', 'show_home', 'show_about', 'order', 'is_active')
    list_editable = ('show_home', 'show_about', 'order', 'is_active')
    list_filter = ('is_active', 'show_home', 'show_about')
    search_fields = ('title', 'description')
    fieldsets = (
        ('IN-04 · Inicio / NO-06 · Nosotros — Indicador corporativo', {
            'fields': ('title', ('prefix', 'value', 'suffix'), 'description'),
            'description': 'El indicador puede mostrarse en ambas páginas; publica únicamente cifras aprobadas.',
        }),
        ('Dónde mostrar y orden', {'fields': (('show_home', 'show_about'), 'order', 'is_active')}),
    )
    @admin.display(description='valor')
    def formatted_value(self, obj):
        return f'{obj.prefix}{obj.value}{obj.suffix}'
@admin.register(ProcessStep)
class ProcessStepAdmin(admin.ModelAdmin):
    list_display = ('number', 'title', 'order', 'is_active')
    list_display_links = ('number', 'title')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('title', 'description')
    fieldsets = (
        ('IN-07 · Proceso de trabajo — Etapa', {
            'description': 'Bloque Diagnóstico / Estrategia / Acompañamiento en Inicio.',
            'fields': ('number', 'title', 'description', 'icon_class'),
        }),
        ('Orden y publicación', {'fields': ('order', 'is_active')}),
    )


# GRAVIOR · IN-02/03/04: configuración específica de Inicio, sin duplicar AboutPage.
from apps.core.admin_utils import SingletonAdminMixin
from django.templatetags.static import static
from django.utils.html import format_html
from django.urls import reverse
from .models import HomePageContent


# IN-07: editar el CTA existente desde Inicio, sin crear campos duplicados en la BD.
PROCESS_CTA_FIELDS = {
    'process_cta_title': 'title', 'process_cta_button_text': 'button_text',
    'process_cta_button_url': 'button_url', 'process_cta_active': 'is_active',
}


def can_edit_process_cta(request):
    action = 'change' if CallToAction.objects.filter(code='home_process').exists() else 'add'
    return request.user.has_perm(f'core.{action}_calltoaction')


class HomePageContentForm(forms.ModelForm):
    process_cta_title = forms.CharField(label='IN-07.02 · Título principal [CallToAction.title]', max_length=150, required=False)
    process_cta_button_text = forms.CharField(label='IN-07.03 · Texto del botón [CallToAction.button_text]', max_length=60, required=False)
    process_cta_button_url = forms.CharField(label='IN-07.04 · Enlace del botón [CallToAction.button_url]', max_length=500, required=False,
        help_text='Ruta interna, https://, mailto: o tel:.')
    process_cta_active = forms.BooleanField(label='IN-07.05 · Mostrar título y botón [CallToAction.is_active]', required=False,
        help_text='Independiente de la publicación general de la sección.')

    class Meta:
        model = HomePageContent
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.process_cta = CallToAction.objects.filter(code='home_process').first()
        if self.process_cta:
            for name, source in PROCESS_CTA_FIELDS.items():
                if name in self.fields:
                    self.initial.setdefault(name, getattr(self.process_cta, source))

    def clean(self):
        cleaned = super().clean()
        if not all(name in self.fields and name in cleaned and not self.fields[name].disabled for name in PROCESS_CTA_FIELDS):
            return cleaned
        if not self.process_cta and not any(cleaned[name] for name in PROCESS_CTA_FIELDS):
            return cleaned
        for name, source in PROCESS_CTA_FIELDS.items():
            try:
                CallToAction._meta.get_field(source).clean(cleaned[name], self.process_cta or CallToAction(code='home_process'))
            except ValidationError as exc:
                self.add_error(name, exc)
        return cleaned


@admin.register(HomePageContent)
class HomePageContentAdmin(SingletonAdminMixin, admin.ModelAdmin):
    form = HomePageContentForm
    readonly_fields = ('preview_about_detail', 'preview_why_support', 'solution_tabs_link', 'process_steps_link', 'created_at', 'updated_at')
    fieldsets = (
        ('IN-02 · Franja de tres mensajes', {
            'fields': ('marquee_message_1', 'marquee_message_2', 'marquee_message_3'),
        }),
        ('IN-03 · Sobre GRAVIOR', {
            'fields': (('about_detail_image', 'preview_about_detail'),),
            'description': 'El título, la descripción y la foto principal se editan en AboutPage y se comparten con Nosotros. El video también se encuentra en AboutPage.corporate_video_url.',
        }),
        ('IN-04 · ¿Por qué GRAVIOR?', {
            'fields': ('why_heading', ('why_support_image', 'preview_why_support'),
                       'why_support_before', 'why_support_emphasis'),
            'description': 'Las tres tarjetas y los indicadores se administran por separado desde Differential y Statistic.',
        }),
        ('IN-05 · Soluciones y pestañas', {
            'fields': ('use_custom_solution_tabs', 'solution_tabs_link'),
            'description': 'Interruptor general de IN-05. Configura las pestañas en Inicio > IN-05 · Pestañas de soluciones. Si se desactiva, o no hay pestañas publicables, se oculta toda la sección. No se recuperan contenidos automáticos.'
        }),
        ('IN-06 · Conocimiento aplicado y acompañamiento en campo', {
            'fields': ('knowledge_label', 'knowledge_heading',
                       'knowledge_main_image', 'knowledge_video_image', 'knowledge_video_url',
                       'knowledge_icon_image', 'knowledge_card_title', 'knowledge_card_label'),
            'description': 'Administra los textos, fotografías y video de acompañamiento en campo. Las áreas de Calidad se administran en su propia página y en IN-05 cuando estén seleccionadas.'
        }),
        ('IN-07 · Proceso de trabajo y contacto comercial', {
            'fields': ('show_process_section', 'process_cta_title', 'process_cta_button_text',
                       'process_cta_button_url', 'process_cta_active', 'process_steps_link'),
            'description': 'Edita el llamado home_process existente. Las etapas se administran por separado. Si no hay etapas activas, la sección se oculta.'
        }),
        ('IN-08 · Equipo técnico destacado y franja animada', {
            'fields': ('team_label', 'team_heading', 'team_decoration_image',
                       'team_marquee_1', 'team_marquee_2', 'team_marquee_3'),
            'description': 'Los integrantes se administran en Equipo > Miembros del equipo. Solo aparecen aquí los integrantes activos con Mostrar en Inicio habilitado, sin límite fijo. No publicar identidades no autorizadas.'
        }),
        ('IN-09 · Experiencias y confianza', {
            'fields': ('show_testimonials', 'testimonials_label', 'testimonials_heading', 'testimonials_summary'),
            'description': 'Testimonios ocultos por defecto. Para publicar, crear registros en IN-09, verificar autorizaciones y activar esta sección.'
        }),
        ('Registro', {'classes': ('collapse',), 'fields': ('created_at', 'updated_at')}),
    )

    def get_form(self, request, obj=None, change=False, **kwargs):
        form = super().get_form(request, obj, change=change, **kwargs)
        if not can_edit_process_cta(request):
            for name in PROCESS_CTA_FIELDS:
                if name in form.base_fields:
                    form.base_fields[name].disabled = True
                    form.base_fields[name].help_text = 'Requiere permiso para editar o crear llamados a la acción.'
        return form

    def save_model(self, request, obj, form, change):
        changed = set(form.changed_data).intersection(PROCESS_CTA_FIELDS)
        if changed:
            if not can_edit_process_cta(request):
                raise PermissionDenied
            defaults = {source: form.cleaned_data[name] for name, source in PROCESS_CTA_FIELDS.items()}
            if form.process_cta or any(defaults.values()):
                CallToAction.objects.update_or_create(code='home_process', defaults=defaults)
        super().save_model(request, obj, form, change)

    @admin.display(description='IN-07.06 · Administrar etapas del proceso')
    def process_steps_link(self, obj):
        url = reverse(f'{self.admin_site.name}:inicio_processstep_changelist')
        return format_html('<a href="{}">Abrir listado de etapas del proceso</a>', url)

    @admin.display(description='Administrar pestañas IN-05')
    def solution_tabs_link(self, obj):
        url = reverse(f'{self.admin_site.name}:inicio_homesolutiontab_changelist')
        return format_html('<a href="{}">Abrir listado de pestañas de soluciones</a>', url)

    @admin.display(description='Imagen actual (o respaldo de static)')
    def preview_about_detail(self, obj):
        image = obj.about_detail_image if obj else None
        url = image.url if image else static('crafto/gravior/home/pollo.webp')
        return format_html('<img src="{}" alt="" style="max-width:220px;max-height:105px;object-fit:contain">', url)

    @admin.display(description='Fotografía de respaldo actual')
    def preview_why_support(self, obj):
        image = obj.why_support_image if obj else None
        url = image.url if image else static('crafto/gravior/home/respaldo-tecnico.png')
        return format_html('<img src="{}" alt="" style="max-width:220px;max-height:105px;object-fit:contain">', url)


# GRAVIOR | IN-05: edición ordenada de las pestañas, sin duplicar genética/productos/calidad.
from .models import HomeSolutionTab


@admin.register(HomeSolutionTab)
class HomeSolutionTabAdmin(admin.ModelAdmin):
    list_display = ('order', 'published_label', 'source_name', 'is_active', 'source_active', 'image_preview')
    list_display_links = ('published_label', 'source_name')
    list_select_related = ('genetic_line', 'product', 'quality_area')
    search_fields = ('label_override', 'title_override', 'genetic_line__name', 'product__name', 'quality_area__name')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active',)
    readonly_fields = ('image_preview',)
    fieldsets = (
        ('IN-05 · 1. Elegir el contenido que representa la pestaña', {
            'fields': ('genetic_line', 'product', 'quality_area'),
            'description': 'Elige una sola opción. Para nuevas pestañas utiliza Genética o Calidad. Producto se conserva como origen histórico; sus enlaces públicos dirigen a Genética. Se muestran todas las pestañas habilitadas si su origen está activo y la sección IN-05 está publicada.'
        }),
        ('IN-05 · 2. Personalizar solo para Inicio (opcional)', {
            'fields': ('label_override', 'title_override', 'text_override',
                       'focus_override', ('image_override', 'image_preview'), 'url_override'),
        }),
        ('IN-05 · 3. Orden y visibilidad', {'fields': ('order', 'is_active')}),
    )

    @admin.display(description='Nombre de pestaña')
    def published_label(self, obj):
        source = obj.genetic_line or obj.product or obj.quality_area
        return obj.label_override or getattr(source, 'name', 'Sin origen')

    @admin.display(description='Origen activo', boolean=True)
    def source_active(self, obj):
        source = obj.genetic_line or obj.product or obj.quality_area
        return bool(source and source.is_active)

    @admin.display(description='Origen / contenido')
    def source_name(self, obj):
        if obj.genetic_line_id:
            return 'Genética · ' + str(obj.genetic_line)
        if obj.product_id:
            return 'Producto archivado · ' + str(obj.product)
        if obj.quality_area_id:
            return 'Calidad · ' + str(obj.quality_area)
        return 'Sin origen'

    @admin.display(description='Fotografía')
    def image_preview(self, obj):
        image = obj.image_override if obj else None
        if not image and obj:
            src = obj.genetic_line or obj.product or obj.quality_area
            image = (src.intro_image if obj.genetic_line_id else
                     getattr(src, 'main_image', None) or getattr(src, 'image', None))
        return image_preview(image, height=80)


# GRAVIOR · IN-09: solo testimonios reales con autorización confirmada.
from .models import HomeTestimonial

@admin.register(HomeTestimonial)
class HomeTestimonialAdmin(admin.ModelAdmin):
    list_display = ('person_name', 'company', 'publication_authorized', 'is_active', 'order')
    list_editable = ('order',)
    list_filter = ('publication_authorized', 'is_active')
    search_fields = ('person_name', 'company', 'quote')
    readonly_fields = ('photo_preview',)
    fieldsets = (
        ('IN-09 · Contenido aprobado', {'fields': ('person_name', 'role', 'company', 'quote', ('photo', 'photo_preview'))}),
        ('IN-09 · Autorización y publicación', {
            'fields': ('publication_authorized', 'is_active', 'order'),
            'description': 'La web solo muestra testimonios cuando ambas casillas están marcadas y la sección IN-09 está activada. No crear nombres ni opiniones de ejemplo.'
        }),
    )

    @admin.display(description='Fotografía')
    def photo_preview(self, obj):
        return image_preview(obj.photo if obj else None, height=75)
