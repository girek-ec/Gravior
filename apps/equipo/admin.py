from django.contrib import admin
from django import forms
from django.utils.html import format_html
from django.templatetags.static import static
from apps.core.models import SiteConfiguration

from apps.core.admin_utils import image_preview

from .models import TeamMember, TeamDepartment
from .contact_channels import contact_channel_details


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
    readonly_fields = ('photo_preview', 'contact_status', 'crop_previews')
    fieldsets = (
        ('EQ-01 · Perfil', {'fields': ('name', 'slug', 'position', 'department', 'specialty', 'short_bio', 'biography', ('photo', 'photo_preview'), 'linkedin_url')}),
        ('Fotografía única · Encuadres independientes', {'fields': ('crop_previews', 'team_focus_x', 'team_focus_y', 'team_zoom', 'contact_focus_x', 'contact_focus_y', 'contact_zoom'), 'description': 'Suba una sola fotografía en Perfil. Ajuste posición y zoom de cada formato y guarde. Recomendado: imagen cuadrada de 1600–2000 px, con espacio alrededor del rostro.'}),
        ('EQ-02 · Contacto público (CO-02)', {
            'fields': ('show_in_contact', ('email', 'contact_show_email'), 'contact_email_source', ('phone', 'contact_show_phone'), 'contact_phone_source', ('whatsapp', 'contact_show_whatsapp'), 'contact_whatsapp_source', 'contact_status'),
            'description': 'Seleccione por separado el origen del correo, teléfono y WhatsApp. En Automático el responsable principal usa los canales institucionales; los demás usan los individuales. Los botones utilizan los mismos números publicados. No se usa otro número si falta el seleccionado o está oculto. WhatsApp requiere código de país y el interruptor global activo. Guardar para actualizar el estado.',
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
        status = []
        for field in ('email', 'phone', 'whatsapp'):
            value, label = contact_channel_details(obj, dep, field)
            enabled = field != 'whatsapp' or bool(config and config.whatsapp_enabled)
            status.append(f'{label}: ' + ('sin dato autorizado en la fuente seleccionada' if not value else 'habilitado (' + value + ')' if enabled else 'WhatsApp global desactivado'))
        status.append('Fotografía: ' + ('perfil único · encuadres independientes' if obj.photo else 'respaldo STATIC'))
        return ' | '.join(status)

    @admin.display(description='Vista previa de ambos encuadres')
    def crop_previews(self, obj):
        master = obj.photo.url if obj and obj.photo else ''
        return format_html(
            '<div id="grv-crop-editor" data-master="{}" data-team-default="{}" data-contact-default="{}">'
            '<div class="grv-crop-grid">'
            '<div><strong>Equipo · 600 × 735</strong><div class="grv-crop-frame grv-crop-vertical"><img alt="Vista previa vertical" data-crop="team"></div><button type="button" data-reset="team">Centrar y restablecer</button></div>'
            '<div><strong>Contacto · 1200 × 800</strong><div class="grv-crop-frame grv-crop-horizontal"><img alt="Vista previa horizontal" data-crop="contact"></div><button type="button" data-reset="contact">Centrar y restablecer</button></div>'
            '</div><p>La posición y el zoom no modifican la fotografía guardada. Los encuadres se aplican al guardar.</p></div>',
            master, static('gravior/team/profile-default.webp'), static('gravior/contact/contacto.webp'))

    @admin.display(description='foto')
    def photo_preview(self, obj):
        return image_preview(obj.photo, height=60) if obj else "—"



@admin.register(TeamDepartment)
class TeamDepartmentAdmin(admin.ModelAdmin):
    list_display = ('name', 'responsible', 'email', 'show_institutional_email', 'phone', 'whatsapp', 'footer_show_email', 'footer_show_phone', 'footer_show_whatsapp', 'show_in_contact', 'order', 'is_active')
    list_editable = ('footer_show_email', 'footer_show_phone', 'footer_show_whatsapp', 'show_in_contact', 'order', 'is_active')
    list_filter = ('is_active', 'show_in_contact', 'show_institutional_email', 'show_email', 'show_phone', 'show_whatsapp', 'footer_show_email', 'footer_show_phone', 'footer_show_whatsapp')
    list_select_related = ('responsible',)
    search_fields = ('name', 'slug', 'responsible__name', 'email', 'phone', 'whatsapp')
    prepopulated_fields = {'slug': ('name',)}
    autocomplete_fields = ('responsible',)
    fieldsets = (
        ('Departamento', {
            'fields': ('name', 'slug', 'responsible'),
            'description': 'El responsable principal es opcional y aparece primero. Contacto muestra únicamente integrantes activos y habilitados.',
        }),
        ('Canales de contacto institucional', {
            'fields': ('email', 'show_institutional_email', 'phone', 'whatsapp', 'whatsapp_message'),
            'description': 'Canales propios del departamento. Escriba directamente el correo institucional. El interruptor de publicación autoriza el correo institucional. Para mostrarlo en el footer, active también su casilla específica. Los integrantes pueden seleccionar estos canales en CO-02; en Automático se utilizan para el responsable principal.',
        }),
        ('FO-01 · Visibilidad en el pie de página', {
            'fields': ('footer_show_email', 'footer_show_phone', 'footer_show_whatsapp'),
            'description': 'Seleccione qué canales institucionales aparecen en el footer. El departamento debe estar activo y el dato debe estar completo. No se sustituye por datos de Configuración general ni de integrantes. El correo requiere publicación institucional y WhatsApp requiere el interruptor global activo. Estas casillas no modifican CO-02.',
        }),
        ('Visibilidad en Contacto', {
            'fields': ('show_email', 'show_phone', 'show_whatsapp', 'show_in_contact'),
            'description': 'Los canales individuales también requieren autorización en la ficha del integrante.',
        }),
        ('Publicación', {'fields': ('order', 'is_active')}),
    )



from . import admin_page  # GRAVIOR_EQUIPO_ADMIN_V1
