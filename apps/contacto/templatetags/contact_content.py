"""CO-02 | Publicación de integrantes de Equipo agrupados por departamento."""
from django import template
from apps.contacto.models import ContactPage
from apps.equipo.contact_channels import public_contact_tabs
from .contact_whatsapp import whatsapp_departamento, whatsapp_numero_departamento

register = template.Library()
register.filter('whatsapp_departamento', whatsapp_departamento)
register.filter('whatsapp_numero_departamento', whatsapp_numero_departamento)

@register.simple_tag
def contact_editor_page():
    return ContactPage.get_current()

@register.simple_tag
def contact_config_tabs():
    return public_contact_tabs()
