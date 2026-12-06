from django.db.models import Prefetch
from django.views.generic import TemplateView
from apps.core.models import SiteConfiguration

from .models import Product, ProductCategory, ProductDocument, ProductFeature, ProductCatalogSEO


def active_products():
    return (Product.objects.filter(is_active=True, category__is_active=True)
            .select_related('category', 'genetic_line')
            .prefetch_related(
                Prefetch('features', queryset=ProductFeature.objects.filter(is_active=True), to_attr='active_features'),
                Prefetch('documents', queryset=ProductDocument.objects.filter(is_active=True), to_attr='active_documents'),
            ))


def _card_points(product):
    """Hasta cinco renglones publicados, obtenidos exclusivamente de datos reales del producto."""
    candidates = []
    for feature in product.active_features:
        if feature.title and feature.title.strip():
            candidates.append({'text': feature.title.strip(), 'href': ''})
    for value in (product.summary, product.application, product.benefits):
        if value and value.strip():
            candidates.append({'text': value.strip(), 'href': ''})
    documents = []
    for doc in product.active_documents:
        if doc.file and doc.title:
            documents.append({'text': doc.title.strip(), 'href': doc.file.url})
    seen = set()
    points = []
    for item in candidates:
        key = item['text'].casefold()
        if key not in seen:
            points.append(item)
            seen.add(key)
        if len(points) == (4 if documents else 5):
            break
    if documents:
        points.append(documents[0])
    return points


DEFAULT_PROPOSAL = [
    'Presentación clara de cada línea y su aplicación.',
    'Información técnica organizada para facilitar decisiones.',
    'Atención comercial para ampliar información.',
    'Calidad y respaldo como parte de la propuesta.',
    'Estructura preparada para nuevas líneas de producto.',
    'Acompañamiento comercial y técnico.',
]


def resolve_proposal(page, featured_product):
    if page.custom_proposal:
        return page.custom_proposal[:6]
    feature_titles = ([f.title.strip() for f in featured_product.active_features if f.title.strip()]
                      if featured_product else [])
    return (feature_titles[:6] + DEFAULT_PROPOSAL)[:6]


class ProductListView(TemplateView):
    """Catálogo informativo con filtro por categoría. Usa el SEO general."""
    template_name = 'gravior/productos.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        categories = list(ProductCategory.objects.filter(is_active=True, products__is_active=True).distinct())
        selected = next((c for c in categories if c.slug == self.request.GET.get('categoria')), None)
        products = active_products()
        if selected:
            products = products.filter(category=selected)
        products = list(products)
        featured_product = next((p for p in products if p.is_featured), products[0] if products else None)
        hero_image = None
        if featured_product:
            hero_image = featured_product.banner_image or featured_product.main_image
        product_page = ProductCatalogSEO.get_current()
        hero_image = product_page.hero_image or hero_image
        proposal = resolve_proposal(product_page, featured_product)
        # PR-03 | WhatsApp de Ventas desde Configuración general (Core)
        config = SiteConfiguration.get_current()
        product_cards = []
        for product in products:
            linea = product.genetic_line
            sales_url = (
                config.whatsapp_department_url(
                    department='ventas',
                    seccion='Productos',
                    producto=product.name,
                    linea=linea.name if linea else '',
                    referencia=product.reference or '',
                ) if config else ''
            )
            product_cards.append({
                'product': product,
                'points': _card_points(product),
                'sales_whatsapp_url': sales_url,
            })
        context.update(
            product_page=product_page,
            product_categories=categories,
            selected_category=selected,
            products=products,
            featured_product=featured_product,
            hero_image=hero_image,
            product_cards=product_cards,
            proposal_left=proposal[:3],
            proposal_right=proposal[3:6],
            category_highlights=[c for c in ProductCategory.objects.filter(is_active=True) if c.description],
        )
        return context
