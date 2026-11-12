"""Contexto público de las tres secciones de Actualidad."""
from .models import NewsPage

def public_news_context():
    return {'news_page': NewsPage.get_current()}
