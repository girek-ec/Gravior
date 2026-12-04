
"""GRAVIOR | Contexto público de Instalaciones, IN-01 a IN-06."""

from .models import FacilityPage, FacilityCategory


def installations_context():
    return {
        # IN-01 a IN-06 | Contenido general
        'facility_page': FacilityPage.get_current(),

        # IN-04.2 | Tarjetas dinámicas
        'facility_cards': FacilityCategory.objects.filter(
            is_active=True
        ).order_by('order', 'pk'),
    }
