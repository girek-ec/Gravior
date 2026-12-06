"""CO-02 | Enlaces de WhatsApp independientes por departamento."""
import re
from urllib.parse import quote
from django import template

register = template.Library()


@register.filter(name='whatsapp_numero_departamento')
def whatsapp_numero_departamento(channel, config):
    if not channel or not config or not config.whatsapp_enabled or not channel.show_whatsapp:
        return ''
    number = channel.whatsapp_number or ''
    return number if re.sub(r'\D', '', number) else ''


@register.filter(name='whatsapp_departamento')
def whatsapp_departamento(channel, config):
    number = whatsapp_numero_departamento(channel, config)
    if not number:
        return ''
    if channel.department == 'informacion':
        url = 'https://wa.me/' + re.sub(r'\D', '', number)
        return url + ('?text=' + quote(channel.whatsapp_message) if channel.whatsapp_message else '')
    return config.build_department_whatsapp_url(number, getattr(channel, 'department_name', channel.name), channel.whatsapp_message, seccion='Contacto')
