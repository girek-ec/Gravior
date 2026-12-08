"""FO-01 | Canales institucionales autorizados exclusivamente para el footer."""
import re
from urllib.parse import quote
from django import template
from apps.equipo.models import TeamDepartment

register = template.Library()


@register.simple_tag
def footer_department_channels(config=None):
    """Sin respaldo global o individual; controles independientes de CO-02."""
    channels, seen = [], set()
    def add(kind, value, key, href, department, icon, label):
        if not value or not key or (department.pk, kind, key) in seen:
            return
        seen.add((department.pk, kind, key))
        channels.append({'kind': kind, 'value': value, 'href': href, 'icon': icon,
                         'department_id': department.pk, 'department_name': department.name,
                         'label': f'{label} · {department.name}'})

    departments = TeamDepartment.objects.filter(is_active=True).order_by('order', 'pk')
    for dep in departments:
        if dep.footer_show_phone:
            value = (dep.phone or '').strip()
            digits = re.sub(r'\D', '', value)
            if digits:
                number = ('+' if value.startswith('+') else '') + digits
                add('phone', value, digits, 'tel:' + number, dep, 'phone', 'Llamar')
        if dep.footer_show_email and dep.show_institutional_email:
            value = (dep.email or '').strip()
            add('email', value, value.casefold(), 'mailto:' + value, dep, 'email', 'Correo')
        if dep.footer_show_whatsapp and config and config.whatsapp_enabled:
            value = (dep.whatsapp or '').strip()
            digits = re.sub(r'\D', '', value)
            if digits and not digits.startswith('0'):
                url = 'https://wa.me/' + digits
                message = (dep.whatsapp_message or '').strip()
                if message:
                    # Same supported substitutions as the existing department channel.
                    for key, replacement in {'departamento': dep.name, 'seccion': 'Pie de página', 'producto': '', 'linea': '', 'referencia': ''}.items():
                        message = message.replace('{' + key + '}', replacement)
                    url += '?text=' + quote(message)
                add('whatsapp', value, digits, url, dep, 'whatsapp', 'WhatsApp')
    return channels
