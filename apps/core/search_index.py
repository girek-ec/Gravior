"""SEO | Sitemap público y directivas de rastreo de GRAVIOR."""
from xml.etree import ElementTree as ET

from django.http import HttpResponse
from django.urls import reverse
from django.views.decorators.http import require_safe

from apps.actualidad.models import Post
from .seo import PAGE_DATA, _absolute, get_object

SITEMAP_NS = 'http://www.sitemaps.org/schemas/sitemap/0.9'


@require_safe
def robots_view(request):
    # No bloquear la redirección de Productos ni los recursos de renderizado.
    body = '\n'.join((
        'User-agent: *',
        'Disallow: /admin/',
        'Sitemap: ' + _absolute(request, reverse('sitemap_xml')),
        '',
    ))
    return HttpResponse(body, content_type='text/plain; charset=utf-8')


@require_safe
def sitemap_view(request):
    # El catálogo SEO es la fuente única de páginas públicas.
    root = ET.Element('urlset', {'xmlns': SITEMAP_NS})
    seen = set()

    def append(path, modified=None):
        location = _absolute(request, path)
        if location in seen:
            return
        seen.add(location)
        node = ET.SubElement(root, 'url')
        ET.SubElement(node, 'loc').text = location
        if modified is not None:
            ET.SubElement(node, 'lastmod').text = modified.isoformat()

    for key, spec in PAGE_DATA.items():
        # Exclusión explícita de la sección retirada, incluso si vuelve al catálogo.
        if key == 'productos' or spec[0] == 'productos:index':
            continue
        obj = get_object(key)
        if getattr(obj, 'seo_noindex', False):
            continue
        append(reverse(spec[0]))

    posts = Post.objects.published().filter(seo_noindex=False).only('slug', 'updated_at')
    for post in posts.iterator():
        append(post.get_absolute_url(), post.updated_at)

    return HttpResponse(ET.tostring(root, encoding='utf-8', xml_declaration=True),
                        content_type='application/xml; charset=utf-8')
