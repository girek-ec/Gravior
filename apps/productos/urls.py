"""Productos retirado de la web pública. Las rutas históricas siguen resolviendo."""
from django.urls import path, re_path
from django.views.generic import RedirectView

app_name = 'productos'

urlpatterns = [
    path('productos/', RedirectView.as_view(pattern_name='genetica:index', permanent=True, query_string=False), name='index'),
    path('productos/<slug:slug>/', RedirectView.as_view(url='/genetica/', permanent=True, query_string=False), name='detail'),
    re_path(r'^productos(?:/.*)?$', RedirectView.as_view(pattern_name='genetica:index', permanent=True, query_string=False)),
]
