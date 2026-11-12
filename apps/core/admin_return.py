"""Navegacion GRAVIOR: volver a la misma seccion tras guardar en Django Admin.

No usa sesiones ni abre redirecciones arbitrarias. Los enlaces del panel llevan
un token firmado con SECRET_KEY, que expira a los 30 dias.
"""
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from django.core import signing
from django.http.response import HttpResponseRedirectBase
from django.template.response import TemplateResponse
from django.urls import reverse

TOKEN_KEY = 'grv_return'
TOKEN_SALT = 'gravior.content-web.section-return.v1'
TOKEN_MAX_AGE = 30 * 24 * 60 * 60


def issue_section_token(slug, number):
    """Solo se emite para una seccion existente del panel actual."""
    from . import content_web

    page = content_web._page_or_404(slug)
    if not page.ready:
        return None
    content_web._section_or_404(page, number)
    return signing.dumps({'s': slug, 'n': number}, salt=TOKEN_SALT, compress=True)


def _return_target(token):
    if not token or len(token) > 2048:
        return None
    try:
        data = signing.loads(token, salt=TOKEN_SALT, max_age=TOKEN_MAX_AGE)
        if not isinstance(data, dict):
            return None
        slug, number = data.get('s'), data.get('n')
        if not isinstance(slug, str) or not isinstance(number, str):
            return None
        from . import content_web
        page = content_web._page_or_404(slug)
        if not page.ready:
            return None
        content_web._section_or_404(page, number)
        return reverse('admin:gravior_cw_section', kwargs={'slug': slug, 'number': number})
    except (signing.BadSignature, signing.SignatureExpired, ValueError, TypeError, LookupError):
        return None
    except Exception as error:
        # Http404 se produce si la pagina/seccion ya no existe.
        from django.http import Http404
        if isinstance(error, Http404):
            return None
        raise


def _token_from_request(request):
    token = request.POST.get(TOKEN_KEY) or request.GET.get(TOKEN_KEY)
    # Django puede almacenar los filtros de la lista en _changelist_filters.
    if not token:
        filters = request.GET.get('_changelist_filters', '')
        if filters:
            token = dict(parse_qsl(filters, keep_blank_values=True)).get(TOKEN_KEY)
    return token


def _set_query(url, key, value):
    """Conserva cualquier filtro preexistente y sustituye solo nuestra clave."""
    split = urlsplit(url)
    query = [(k, v) for k, v in parse_qsl(split.query, keep_blank_values=True) if k != key]
    query.append((key, value))
    return urlunsplit((split.scheme, split.netloc, split.path,
                       urlencode(query, doseq=True), split.fragment))


def link_section_sources(response, slug, number):
    """Marca enlaces Editar/Añadir de CUALQUIER modelo en CUALQUIER seccion."""
    if not isinstance(response, TemplateResponse) or not isinstance(getattr(response, 'context_data', None), dict):
        return response
    token = issue_section_token(slug, number)
    if not token:
        return response
    for src in response.context_data.get('sources', ()):
        if src.get('add_url'):
            src['add_url'] = _set_query(src['add_url'], TOKEN_KEY, token)
        for record in src.get('cards', ()):
            if record.get('edit_url'):
                record['edit_url'] = _set_query(record['edit_url'], TOKEN_KEY, token)
    return response


class GraviorReturnMixin:
    """Se aplica a ModelAdmin al registrarlo en GraviorAdminSite.

    Sin token: se comporta exactamente como el administrador de Django.
    Con token: los formularios saben la seccion de origen.
    """

    def render_change_form(self, request, context, add=False, change=False,
                           form_url='', obj=None):
        response = super().render_change_form(request, context, add=add,
                                              change=change, form_url=form_url, obj=obj)
        token = _token_from_request(request)
        section_url = _return_target(token)
        if section_url and isinstance(response, TemplateResponse):
            response.context_data['gravior_return_token'] = token
            response.context_data['gravior_return_url'] = section_url
            # Se utiliza una plantilla que HEREDA el formulario nativo de Django.
            # Solo se muestra al entrar desde Contenido Web.
            response.template_name = 'admin/gravior_return_change_form.html'
        return response

    def _gravior_redirect_after_save(self, request, response):
        token = _token_from_request(request)
        section_url = _return_target(token)
        if not section_url or not isinstance(response, HttpResponseRedirectBase):
            return response
        if request.POST.get('_popup') or request.GET.get('_popup'):
            return response
        if '_continue' in request.POST or '_addanother' in request.POST or '_saveasnew' in request.POST:
            # La funcionalidad nativa permanece igual; solamente lleva el contexto.
            response['Location'] = _set_query(response['Location'], TOKEN_KEY, token)
        else:
            # Guardar normal regresa a la pantalla desde la que se abrio el editor.
            response['Location'] = section_url
        return response

    def response_add(self, request, obj, post_url_continue=None):
        response = super().response_add(request, obj, post_url_continue=post_url_continue)
        return self._gravior_redirect_after_save(request, response)

    def response_change(self, request, obj):
        response = super().response_change(request, obj)
        return self._gravior_redirect_after_save(request, response)

    def response_delete(self, request, obj_display, obj_id):
        response = super().response_delete(request, obj_display, obj_id)
        return self._gravior_redirect_after_save(request, response)
