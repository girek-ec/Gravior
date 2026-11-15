"""CO-02 | Pestañas de Contacto basadas exclusivamente en Configuración general.
No consulta ContactChannel ni crea un administrador paralelo.
"""
from types import SimpleNamespace
import re
from django import template
from apps.contacto.models import ContactPage
from apps.core.models import SiteConfiguration, CorporateEmail
from .contact_whatsapp import whatsapp_departamento, whatsapp_numero_departamento

register = template.Library()
register.filter('whatsapp_departamento', whatsapp_departamento)
register.filter('whatsapp_numero_departamento', whatsapp_numero_departamento)

DEPARTMENTS = (
    ('informacion', 'Información general', 'whatsapp_general_image'),
    ('ventas', 'Ventas', 'whatsapp_sales_image'),
    ('administracion', 'Administración', 'whatsapp_administration_image'),
    ('logistica', 'Logística', 'whatsapp_logistics_image'),
    ('distribucion', 'Distribución', 'whatsapp_distribution_image'),
)

@register.simple_tag
def contact_editor_page():
    return ContactPage.get_current()

def _corporate_email(department, emails):
    # Coincidencia solo con el tipo/etiqueta explícitos; sin inventar correos.
    aliases = {
        'informacion': ('info', 'información', 'informacion', 'general'),
        'ventas': ('ventas', 'comercial'),
        'administracion': ('administracion', 'administración'),
        'logistica': ('logistica', 'logística'),
        'distribucion': ('distribucion', 'distribución'),
    }.get(department, ())
    for email in emails:
        tipo = (email.email_type or '').strip().casefold()
        label = (email.label or '').strip().casefold()
        if tipo in aliases or any(alias in label for alias in aliases):
            return email.email
    return ''

@register.simple_tag
def contact_config_tabs():
    config = SiteConfiguration.get_current()
    if config is None:
        return []
    emails = list(CorporateEmail.objects.filter(is_active=True).order_by('order', 'pk'))
    tabs = []
    for key, label, image_field in DEPARTMENTS:
        if not getattr(config, f'contact_{key}_enabled', True):
            continue
        email = _corporate_email(key, emails)
        if key == 'informacion' and not email:
            email = config.main_email or ''
        # El teléfono de llamadas es distinto del WhatsApp, excepto el general
        # que ya tenía su propio campo "phone" en SiteConfiguration.
        phone = ((config.phone or '') if key == 'informacion' else
                 (getattr(config, f'contact_{key}_phone', '') or '')).strip()
        digits = re.sub(r'\D', '', phone)
        show_phone = bool(digits and getattr(config, f'contact_{key}_show_phone', True))
        phone_link = ('+' if phone.startswith('+') else '') + digits if show_phone else ''
        tabs.append(SimpleNamespace(
            department=key, name=label,
            heading=getattr(config, f'contact_{key}_heading', '') or label,
            description=getattr(config, f'contact_{key}_description', '') or '',
            email=email, phone=phone if show_phone else '',
            phone_link=phone_link,
            show_whatsapp=getattr(config, f'contact_{key}_show_whatsapp', True),
            tab_image=getattr(config, image_field, None),
        ))
    return tabs
