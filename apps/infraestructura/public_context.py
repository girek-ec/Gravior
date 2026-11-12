"""Datos públicos de las 7 secciones de Instalaciones."""
from .models import FacilityPage, Facility, FacilityAccordionItem, FacilityMetric

def installations_context():
    return {
        'facility_page': FacilityPage.get_current(),
        'facility_cards': Facility.objects.filter(is_active=True, category__is_active=True).select_related('category').order_by('order', 'pk'),
        'facility_accordion': FacilityAccordionItem.objects.filter(is_active=True).order_by('order', 'pk')[:6],
        'facility_metrics': FacilityMetric.objects.filter(is_active=True).order_by('order', 'pk')[:4],
    }
