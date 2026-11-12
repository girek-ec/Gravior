"""Editorial de Equipo: no sustituye el ModelAdmin ya registrado de TeamMember."""
from django.contrib import admin
from django.utils.html import format_html
from .models import TeamPage, TeamMember


def preview(file):
    if not file:
        return 'Sin imagen: se mostrará la alternativa de static.'
    try:
        return format_html('<img src="{}" style="max-width:180px;max-height:90px;object-fit:contain">', file.url)
    except (AttributeError, ValueError):
        return 'Imagen sin vista previa'


@admin.register(TeamPage)
class TeamPageAdmin(admin.ModelAdmin):
    readonly_fields = ('hero_preview', 'intro_preview')
    fieldsets = (
        ('EQ-01 · Portada del equipo', {'fields': ('page_title', 'hero_heading', 'hero_image', 'hero_preview')}),
        ('EQ-02 · Presentación', {'fields': ('intro_heading', 'intro_decoration_image', 'intro_round_image', 'intro_preview', 'intro_callout_title', 'intro_callout_description')}),
        ('EQ-03 · Integrantes', {'fields': ('section_decoration_image', 'contact_cta_text', 'contact_cta_url'), 'description': 'Los integrantes se editan en Miembros del equipo. No se publicarán personas de ejemplo.'}),
    )
    def has_add_permission(self, request):
        return super().has_add_permission(request) and not TeamPage.objects.exists()
    def has_delete_permission(self, request, obj=None):
        return False
    @admin.display(description='Imagen de portada')
    def hero_preview(self, obj):
        return preview(obj.hero_image)
    @admin.display(description='Fotografía circular')
    def intro_preview(self, obj):
        return preview(obj.intro_round_image)


# Añade las opciones de Equipo al administrador existente de integrantes.
member_admin = admin.site._registry.get(TeamMember)
if member_admin:
    if 'is_team_lead' not in member_admin.list_display:
        member_admin.list_display = (*member_admin.list_display[:4], 'is_team_lead', *member_admin.list_display[4:])
    if 'is_team_lead' not in member_admin.list_filter:
        member_admin.list_filter = (*member_admin.list_filter, 'is_team_lead')
    if member_admin.fieldsets and 'is_team_lead' not in str(member_admin.fieldsets):
        fieldsets = list(member_admin.fieldsets)
        for pos, (title, options) in enumerate(fieldsets):
            if 'is_featured' in str(options.get('fields', ())):
                replacement = dict(options)
                replacement['fields'] = (*options['fields'], 'is_team_lead')
                fieldsets[pos] = (title, replacement)
                break
        else:
            fieldsets.append(('Destacado en Equipo', {'fields': ('is_team_lead',)}))
        member_admin.fieldsets = tuple(fieldsets)
