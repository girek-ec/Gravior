from django.templatetags.static import static

from .models import CallToAction, SiteConfiguration, SocialNetwork

# Imágenes de la maqueta usadas mientras no se carguen las oficiales en la configuración general.
FALLBACK_LOGO = 'crafto/images/demo-gym-and-fitness-logo-black.png'
FALLBACK_LOGO_WHITE = 'crafto/images/demo-gym-and-fitness-logo-white.png'
FALLBACK_FAVICON = 'crafto/images/gravior-114x114.png'


def _image_url(image, fallback):
    return image.url if image else static(fallback)


def institutional_emails():
    """Correos de departamentos activos autorizados para el footer."""
    from apps.equipo.models import TeamDepartment
    result, seen = [], set()
    for department in TeamDepartment.objects.filter(is_active=True, show_institutional_email=True).exclude(email='').order_by('order', 'pk'):
        key = department.email.strip().casefold()
        if key and key not in seen:
            seen.add(key)
            result.append(department)
    return result


def site(request):
    """Datos corporativos globales para header, footer, WhatsApp y SEO por defecto.

    Funciona aunque todavía no exista la configuración: las variables quedan vacías.
    """
    if request.path.startswith('/admin/'):
        return {}
    config = SiteConfiguration.get_current()
    return {
        'site_config': config,
        'department_emails': institutional_emails(),
        'social_networks': list(SocialNetwork.objects.filter(is_active=True)),
        'whatsapp_url': config.whatsapp_url if config else '',
        # Llamados a la acción por identificador: {{ ctas.header_contact.button_text }}
        'ctas': {cta.code: cta for cta in CallToAction.objects.filter(is_active=True)},
        'logo_url': _image_url(config and config.logo, FALLBACK_LOGO),
        'logo_white_url': _image_url(config and config.logo_white, FALLBACK_LOGO_WHITE),
        'favicon_url': _image_url(config and config.favicon, FALLBACK_FAVICON),
    }
