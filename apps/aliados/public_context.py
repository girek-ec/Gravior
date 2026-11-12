"""Contenido institucional para la plantilla de Aliados."""
from .models import Partner, PartnerPage


def public_partner_context():
    return {
        'partner_page': PartnerPage.get_current(),
        'partners': Partner.objects.filter(is_active=True).order_by('order','pk'),
    }
