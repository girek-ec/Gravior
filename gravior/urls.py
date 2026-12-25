"""
URLs del sitio GRAVIOR (solo español, sin prefijo de idioma).

Cada app declara sus rutas completas en su propio urls.py.
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.static import serve
from django.views.generic import RedirectView
from django.templatetags.static import static as static_url
from apps.core.seo import social_image_view
from apps.core.search_index import robots_view, sitemap_view

urlpatterns = [
    path('favicon.ico', RedirectView.as_view(url=static_url('gravior/favicon.ico'), permanent=False), name='favicon'),
    path('favicon.png', RedirectView.as_view(url=static_url('gravior/icons/favicon-96x96.png'), permanent=False), name='favicon_png'),
    # iOS también busca variantes en la raíz, por ejemplo apple-touch-icon-120x120-precomposed.png.
    re_path(r'^apple-touch-icon(?:-\d+x\d+)?(?:-precomposed)?\.png$', RedirectView.as_view(url=static_url('gravior/icons/apple-touch-icon.png'), permanent=False), name='apple_touch_icon'),
    path('robots.txt', robots_view, name='robots_txt'),
    path('sitemap.xml', sitemap_view, name='sitemap_xml'),
    path('admin/', admin.site.urls),
    path('seo/imagen/<slug:key>.jpg', social_image_view, name='seo_image'),
    path('', include('apps.inicio.urls')),
    path('', include('apps.empresa.urls')),
    path('', include('apps.genetica.urls')),
    path('', include('apps.calidad.urls')),
    path('', include('apps.productos.urls')),
    path('', include('apps.infraestructura.urls')),
    path('', include('apps.equipo.urls')),
    path('', include('apps.aliados.urls')),
    path('', include('apps.actualidad.urls')),
    path('', include('apps.contacto.urls')),
]

if settings.DEBUG:
    # MEDIA en desarrollo local.
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
elif getattr(settings, 'SERVE_MEDIA_WITH_DJANGO', False):
    # MEDIA en Docker, habilitado expresamente desde .env.
    urlpatterns += [
        re_path(r'^media/(?P<path>.*)$', serve, {'document_root': settings.MEDIA_ROOT}),
    ]