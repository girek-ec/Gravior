from django.contrib import admin
from django import forms
from django.utils.html import format_html
from django.templatetags.static import static
from apps.core.models import SiteConfiguration

from apps.core.admin_utils import image_preview

from .models import TeamMember, TeamDepartment


class TeamMemberForm(forms.ModelForm):
    class Meta:
        model = TeamMember
        fields = '__all__'
        widgets = {
            'team_focus_x': forms.NumberInput(attrs={'type': 'range', 'min': 0, 'max': 100, 'step': 1}),
            'team_focus_y': forms.NumberInput(attrs={'type': 'range', 'min': 0, 'max': 100, 'step': 1}),
            'team_zoom': forms.NumberInput(attrs={'type': 'range', 'min': 100, 'max': 200, 'step': 1}),
            'contact_focus_x': forms.NumberInput(attrs={'type': 'range', 'min': 0, 'max': 100, 'step': 1}),
            'contact_focus_y': forms.NumberInput(attrs={'type': 'range', 'min': 0, 'max': 100, 'step': 1}),
            'contact_zoom': forms.NumberInput(attrs={'type': 'range', 'min': 100, 'max': 200, 'step': 1}),
        }


@admin.register(TeamMember)
class TeamMemberAdmin(admin.ModelAdmin):
    form = TeamMemberForm

    class Media:
        css = {'all': ('gravior/admin/image-cropper.css',)}
        js = ('gravior/admin/image-cropper.js',)

    list_display = ('photo_preview', 'name', 'position', 'department', 'is_team_lead', 'is_featured', 'show_in_team', 'show_in_contact', 'order', 'is_active')
    list_display_links = ('photo_preview', 'name')
    list_editable = ('is_featured', 'show_in_team', 'show_in_contact', 'order', 'is_active')
    list_filter = ('is_active', 'department', 'is_featured', 'is_team_lead', 'show_in_team', 'show_in_contact')
    search_fields = ('name', 'position', 'specialty', 'short_bio')
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ('photo_preview', 'contact_photo_preview', 'contact_status', 'crop_previews')
    fieldsets = (
        ('EQ-01 · Perfil', {'fields': ('name', 'slug', 'position', 'department', 'specialty', 'short_bio', 'biography', ('photo', 'photo_preview'), 'linkedin_url')}),
        ('Fotografía única · Encuadres independientes', {'fields': ('crop_previews', 'team_focus_x', 'team_focus_y', 'team_zoom', 'contact_focus_x', 'contact_focus_y', 'contact_zoom'), 'description': 'Suba una sola fotografía en Perfil. Ajuste posición y zoom de cada formato y guarde. Recomendado: imagen cuadrada de 1600–2000 px, con espacio alrededor del rostro.'}),
        ('Fotografía horizontal alternativa (opcional)', {'classes': ('collapse',), 'fields': ('contact_use_separate_photo', ('contact_photo', 'contact_photo_preview')), 'description': 'Desmarque la opción para reutilizar la fotografía de Perfil. Las fotos alternativas existentes se conservan.'}),
        ('EQ-02 · Contacto público (CO-02)', {
            'fields': ('show_in_contact', ('email', 'contact_show_email'), ('phone', 'contact_show_phone'), ('whatsapp', 'contact_show_whatsapp'), 'contact_status'),
            'description': 'Complete los datos autorizados del integrante. La fotografía y sus encuadres se gestionan en la sección anterior. Los tres controles del departamento también deben estar habilitados. WhatsApp requiere código de país y el interruptor global activo. Guardar para actualizar el estado.',
        }),
        ('EQ-03 · Publicación', {'fields': ('is_featured', 'is_team_lead', 'show_in_team', 'order', 'is_active')}),
    )

    @admin.display(description='Estado de publicación guardado')
    def contact_status(self, obj):
        if not obj or not obj.pk:
            return 'Guarde el integrante para comprobar su publicación.'
        dep = obj.department
        if not obj.is_active or not obj.show_in_contact or not dep or not dep.is_active or not dep.show_in_contact:
            return 'No publicado: compruebe que el integrante y su departamento estén activos y habilitados para Contacto.'
        config = SiteConfiguration.get_current()
        checks = (
            ('Correo', obj.email, obj.contact_show_email and dep.show_email),
            ('Teléfono', obj.phone, obj.contact_show_phone and dep.show_phone),
            ('WhatsApp', obj.whatsapp, obj.contact_show_whatsapp and dep.show_whatsapp and bool(config and config.whatsapp_enabled)),
        )
        status = [f'{label}: ' + ('sin dato' if not value else 'habilitado' if enabled else 'bloqueado por visibilidad') for label, value, enabled in checks]
        status.append('Foto horizontal: ' + ('alternativa' if obj.contact_use_separate_photo and obj.contact_photo else 'fotografía de perfil' if obj.photo else 'alternativa disponible' if obj.contact_photo else 'respaldo STATIC'))
        return ' | '.join(status)

    @admin.display(description='Vista previa de ambos encuadres')
    def crop_previews(self, obj):
        master = obj.photo.url if obj and obj.photo else ''
        alternative = obj.contact_photo.url if obj and obj.contact_photo else ''
        return format_html(
            '<div id="grv-crop-editor" data-master="{}" data-alternative="{}" data-team-default="{}" data-contact-default="{}">'
            '<div class="grv-crop-grid">'
            '<div><strong>Equipo · 600 × 735</strong><div class="grv-crop-frame grv-crop-vertical"><img alt="Vista previa vertical" data-crop="team"></div><button type="button" data-reset="team">Centrar y restablecer</button></div>'
            '<div><strong>Contacto · 1200 × 800</strong><div class="grv-crop-frame grv-crop-horizontal"><img alt="Vista previa horizontal" data-crop="contact"></div><button type="button" data-reset="contact">Centrar y restablecer</button></div>'
            '</div><p>La posición y el zoom no modifican la fotografía guardada. Los encuadres se aplican al guardar.</p></div>',
            master, alternative, static('gravior/team/profile-default.webp'), static('gravior/contact/contacto.webp'))

    @admin.display(description='foto')
    def photo_preview(self, obj):
        return image_preview(obj.photo, height=60) if obj else "—"

    @admin.display(description='foto horizontal')
    def contact_photo_preview(self, obj):
        return image_preview(obj.contact_photo, height=80) if obj else "—"


@admin.register(TeamDepartment)
class TeamDepartmentAdmin(admin.ModelAdmin):
    list_display = ('name', 'responsible', 'show_email', 'show_phone', 'show_whatsapp', 'show_in_contact', 'order', 'is_active')
    list_editable = ('show_email', 'show_phone', 'show_whatsapp', 'show_in_contact', 'order', 'is_active')
    list_filter = ('is_active', 'show_in_contact')
    search_fields = ('name', 'heading', 'responsible__name')
    prepopulated_fields = {'slug': ('name',)}
    autocomplete_fields = ('responsible', 'corporate_email')
    readonly_fields = ('photo_preview',)
    fieldsets = (
        ('Departamento', {'fields': ('name', 'slug', 'responsible'), 'description': 'El responsable principal es opcional y aparece primero. Contacto muestra únicamente integrantes activos y habilitados.'}),
        ('Datos institucionales conservados', {'classes': ('collapse',), 'fields': ('heading', 'description', ('photo', 'photo_preview'), 'corporate_email', 'phone', 'whatsapp'), 'description': 'Datos históricos y de compatibilidad con enlaces corporativos. No se muestran como respaldo en CO-02.'}),
        ('Mensaje de WhatsApp', {'fields': ('whatsapp_message',)}),
        ('Publicación en Contacto', {'fields': ('show_email', 'show_phone', 'show_whatsapp', 'show_in_contact', 'order', 'is_active')}),
    )

    @admin.display(description='foto horizontal')
    def photo_preview(self, obj):
        return image_preview(obj.photo, height=80) if obj else "—"

from . import admin_page  # GRAVIOR_EQUIPO_ADMIN_V1
