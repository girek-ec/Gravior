"""WhatsApp para pestañas de Contacto: una sola fuente, SiteConfiguration (CG-03 / CG-WA)."""
from django import template

register = template.Library()

DEPARTMENT_NUMBERS = {
    'ventas': 'whatsapp_sales_number',
    'administracion': 'whatsapp_administration_number',
    'logistica': 'whatsapp_logistics_number',
    'distribucion': 'whatsapp_distribution_number',
}


@register.filter(name='whatsapp_departamento')
def whatsapp_departamento(channel, config):
    """Construye enlace y mensaje usando los métodos existentes de SiteConfiguration."""
    if not channel or not config or not getattr(config, 'whatsapp_enabled', False) or not getattr(channel, 'show_whatsapp', True):
        return ''
    department = getattr(channel, 'department', '')
    if department == 'informacion':
        return getattr(config, 'whatsapp_url', '') or ''
    if department in DEPARTMENT_NUMBERS:
        # Evita enviar consultas departamentales al WhatsApp general por accidente.
        if not getattr(config, DEPARTMENT_NUMBERS[department], ''):
            return ''
        return config.whatsapp_department_url(department, seccion='Contacto')
    return ''  # 'otro' no debe asumir un número sin autorización


@register.filter(name='whatsapp_numero_departamento')
def whatsapp_numero_departamento(channel, config):
    """Número para mostrar; respeta el fallback general del método central."""
    if not channel or not config or not getattr(config, 'whatsapp_enabled', False) or not getattr(channel, 'show_whatsapp', True):
        return ''
    department = getattr(channel, 'department', '')
    if department == 'informacion':
        return getattr(config, 'whatsapp_number', '') or ''
    field = DEPARTMENT_NUMBERS.get(department)
    if field:
        return getattr(config, field, '') or ''
    return ''
