"""Datos editoriales de Contacto sin alterar ContactView ni su seguridad."""
from django import template
from apps.contacto.models import ContactPage, ContactChannel
register = template.Library()

@register.simple_tag
def contact_editor_page():
    return ContactPage.get_current()

@register.simple_tag
def contact_editor_channels():
    return ContactChannel.objects.filter(is_active=True).order_by('order', 'pk')
