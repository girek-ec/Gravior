"""SEO dinámico por página (no por sección). Genera títulos, Open Graph y miniatura social."""
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import urljoin, urlsplit

from django.apps import apps
from django.conf import settings
from django.contrib.staticfiles import finders
from django.http import FileResponse, Http404
from django.templatetags.static import static
from django.urls import reverse
from django.utils.html import strip_tags
from django.utils.text import Truncator

# url name, modelo de página, título genérico y respaldo STATIC probado en el proyecto.
PAGE_DATA = {
    'inicio': ('inicio:index', 'inicio.HomePageContent', 'Inicio', 'crafto/images/gravior/home/hero-01.jpg'),
    'nosotros': ('empresa:index', 'empresa.AboutPage', 'Nosotros', 'crafto/gravior/about/about-main.webp'),
    'genetica': ('genetica:index', 'genetica.GeneticsPage', 'Genética avícola', 'crafto/gravior/genetics/genetics-hero.webp'),
    'calidad': ('calidad:index', 'calidad.QualityPage', 'Calidad y bioseguridad', 'crafto/gravior/quality/placeholder-hero.webp'),
    'productos': ('productos:index', 'productos.ProductCatalogSEO', 'Productos', 'gravior/products/placeholder-hero.webp'),
    'instalaciones': ('infraestructura:index', 'infraestructura.FacilityPage', 'Instalaciones', 'gravior/facilities/hero.webp'),
    'equipo': ('equipo:index', 'equipo.TeamPage', 'Equipo técnico', 'gravior/team/hero-default.webp'),
    'aliados': ('aliados:index', 'aliados.PartnerPage', 'Aliados', 'gravior/partners/hero-default.webp'),
    'actualidad': ('actualidad:index', 'actualidad.NewsPage', 'Actualidad', 'gravior/news/hero-default.webp'),
    'contacto': ('contacto:index', 'contacto.ContactPage', 'Contacto', 'gravior/contact/hero-default.webp'),
}
MODEL_TO_KEY = {spec[1]: key for key, spec in PAGE_DATA.items()}
MODEL_TO_KEY['actualidad.Post'] = 'post'
FALLBACK_CORPORATE = 'crafto/images/gravior/home/hero-01.jpg'
IMAGE_WIDTH, IMAGE_HEIGHT = 1200, 630


def key_for_model(obj):
    if not obj:
        return ''
    root = MODEL_TO_KEY.get(obj._meta.label, '')
    return ('post-' + obj.slug if root == 'post' and obj.slug else '') if root == 'post' else root


def key_from_request(request):
    name = getattr(getattr(request, 'resolver_match', None), 'view_name', '')
    if name == 'actualidad:detail':
        slug = getattr(request.resolver_match, 'kwargs', {}).get('slug', '')
        return ('post-' + slug) if slug else ''
    for key, (view_name, _, _, _) in PAGE_DATA.items():
        if name == view_name:
            return key
    return ''


def get_object(key, allow_draft=False):
    if key.startswith('post-'):
        slug = key[5:]
        if not slug:
            return None
        model = apps.get_model('actualidad', 'Post')
        qs = model.objects.all() if allow_draft else model.objects.published()
        return qs.filter(slug=slug).first()
    info = PAGE_DATA.get(key)
    return apps.get_model(info[1]).objects.first() if info else None


def _first(obj, names):
    if obj is None:
        return ''
    for name in names:
        value = getattr(obj, name, None)
        if value and isinstance(value, str) and value.strip():
            return value.strip()
    return ''


def auto_texts(key, obj=None, config=None):
    title = PAGE_DATA.get(key, ('', '', 'Actualidad', ''))[2] if not key.startswith('post-') else 'Artículo'
    desc = ''
    if key == 'inicio':
        slide = apps.get_model('inicio', 'HeroSlide').objects.filter(is_active=True).order_by('order','pk').first()
        title = _first(slide, ('title',)) or _first(obj, ('why_heading',)) or 'Inicio'
        desc = _first(slide, ('description',)) or _first(obj, ('marquee_message_1',))
    elif key == 'nosotros':
        title = _first(obj, ('page_title',)) or title
        desc = _first(obj, ('company_description', 'intro', 'value_proposition'))
    elif key == 'genetica':
        title = _first(obj, ('headline', 'page_title')) or title
        line = apps.get_model('genetica', 'GeneticLine').objects.filter(is_active=True, technical_sections__is_active=True).order_by('order', 'pk').distinct().first()
        desc = _first(line, ('summary',)) or ' '.join(x for x in (_first(line, ('intro_text',)), _first(line, ('intro_highlight',))) if x)
    elif key == 'calidad':
        title = _first(obj, ('page_title','intro_heading')) or title
        desc = _first(obj, ('description', 'intro', 'quality_commitment'))
    elif key == 'productos':
        product = apps.get_model('productos', 'Product').objects.filter(is_active=True, category__is_active=True).order_by('-is_featured','order','pk').first()
        title = _first(obj, ('hero_heading', 'page_title')) or title
        desc = _first(product, ('summary',)) or _first(config, ('short_description',))
    elif key == 'instalaciones':
        title = _first(obj, ('hero_heading','page_title')) or title
        desc = _first(obj, ('intro_description', 'purpose_description'))
    elif key == 'equipo':
        title = _first(obj, ('hero_heading','page_title')) or title
        desc = _first(obj, ('intro_callout_description', 'intro_heading'))
    elif key == 'aliados':
        title = _first(obj, ('hero_heading','page_title')) or title
        desc = _first(obj, ('intro_description','cards_description'))
    elif key == 'actualidad':
        title = _first(obj, ('hero_heading','page_title')) or title
        desc = _first(obj, ('cards_description',))
    elif key == 'contacto':
        title = _first(obj, ('hero_heading','page_title')) or title
        desc = _first(config, ('short_description',)) or _first(obj, ('map_phone_prompt',))
    elif key.startswith('post-'):
        title = _first(obj, ('title',)) or title
        desc = _first(obj, ('excerpt', 'content'))
    desc = re.sub(r'\s+', ' ', strip_tags(desc)).strip() or _first(config, ('short_description', 'default_seo_description'))
    clean_title = re.sub(r'\s+', ' ', strip_tags(title)).strip()
    brand = _first(config, ('company_name',)) or 'GRAVIOR'
    full_title = clean_title if brand.casefold() in clean_title.casefold() else f'{clean_title} | {brand}'
    return Truncator(full_title).chars(70), Truncator(desc).chars(160)


def image_sources(key, obj=None, config=None):
    """Prioridad real: personalizada > MEDIA de cabecera > STATIC de página > corporativa."""
    if obj is None:
        obj = get_object(key)
    sources = []
    if obj is not None and getattr(obj, 'seo_image', None):
        sources.append(('PERSONALIZADA', obj.seo_image, ''))
    source_field = {
        'nosotros':'main_image', 'genetica':'hero_image', 'calidad':'main_image', 'productos':'hero_image',
        'instalaciones':'hero_image', 'equipo':'hero_image', 'aliados':'hero_image',
        'actualidad':'hero_image', 'contacto':'hero_image',
    }.get(key)
    if source_field and obj is not None and getattr(obj, source_field, None):
        sources.append(('MEDIA', getattr(obj, source_field), ''))
    if key == 'inicio':
        slide = apps.get_model('inicio','HeroSlide').objects.filter(is_active=True).order_by('order','pk').first()
        if slide and slide.desktop_image:
            sources.append(('MEDIA', slide.desktop_image, ''))
    if key == 'productos':
        product = apps.get_model('productos','Product').objects.filter(is_active=True, category__is_active=True).order_by('-is_featured','order','pk').first()
        if product:
            if product.banner_image:
                sources.append(('MEDIA', product.banner_image, ''))
            if product.main_image:
                sources.append(('MEDIA', product.main_image, ''))
    if key.startswith('post-') and obj:
        if obj.main_image:
            sources.append(('MEDIA', obj.main_image, ''))
    static_fallback = PAGE_DATA[key][3] if key in PAGE_DATA else 'gravior/news/hero-default.webp'
    sources.append(('STATIC', None, static_fallback))
    if static_fallback != FALLBACK_CORPORATE:
        sources.append(('CORPORATIVA', None, FALLBACK_CORPORATE))
    if config and getattr(config, 'logo', None):
        sources.append(('LOGO', config.logo, ''))
    return sources


def usable_source(sources):
    """Localiza la primera imagen presente; evita rutas MEDIA rotas o de cero bytes."""
    for label, field, path in sources:
        try:
            if field:
                if not field.name or not field.storage.exists(field.name):
                    continue
                size = field.size
                if not size:
                    continue
                try:
                    mtime = field.storage.get_modified_time(field.name).isoformat()
                except (OSError, NotImplementedError):
                    mtime = ''
                signature = f'media:{field.name}:{size}:{mtime}'
                return {'label':label, 'field':field, 'path':'', 'url':field.url,'signature':signature}
            if path:
                located = finders.find(path)
                if not located:
                    continue
                file_path = Path(located)
                if file_path.is_file() and file_path.stat().st_size > 0:
                    st = file_path.stat()
                    return {'label':label,'field':None,'path':file_path,'url':static(path),
                            'signature':f'static:{path}:{st.st_size}:{st.st_mtime_ns}'}
        except (OSError, ValueError, AttributeError, NotImplementedError):
            continue
    return None


def _absolute(request, path):
    base = getattr(settings, 'SEO_SITE_URL', '')
    if base:
        parsed = urlsplit(base)
        if parsed.scheme in ('https', 'http') and parsed.netloc:
            return urljoin(base.rstrip('/') + '/', path.lstrip('/'))
    return request.build_absolute_uri(path)


def social_signature(key, obj=None, config=None, source=None):
    if source is None:
        source = usable_source(image_sources(key, obj, config))
    fx = getattr(obj, 'seo_focus_x', 50) if obj is not None else 50
    fy = getattr(obj, 'seo_focus_y', 50) if obj is not None else 50
    material = f"social-v2|{key}|{source['signature'] if source else ''}|{fx}|{fy}"
    return hashlib.sha256(material.encode('utf-8')).hexdigest()[:20]


def image_endpoint(key, request=None, obj=None, config=None):
    if obj is None:
        obj = get_object(key)
    if config is None:
        config = apps.get_model('core','SiteConfiguration').objects.first()
    src = usable_source(image_sources(key, obj, config))
    if not src:
        return ''
    uri = reverse('seo_image', kwargs={'key':key}) + '?v=' + social_signature(key, obj, config, src)
    return _absolute(request, uri) if request is not None else uri


def build_seo(request, config=None, explicit_key=None, obj=None):
    key = explicit_key or key_from_request(request)
    if not key or (key not in PAGE_DATA and not key.startswith('post-')):
        return None
    if obj is None:
        obj = get_object(key)
    if key.startswith('post-') and obj is None:
        return None
    if config is None:
        config = apps.get_model('core', 'SiteConfiguration').objects.first()
    generated_title, generated_desc = auto_texts(key, obj, config)
    title = _first(obj, ('seo_title',)) or generated_title
    desc = _first(obj, ('seo_description',)) or generated_desc
    social_title = _first(obj, ('seo_social_title',)) or title
    social_description = _first(obj, ('seo_social_description',)) or desc
    url_path = (obj.get_absolute_url() if key.startswith('post-') else reverse(PAGE_DATA[key][0]))
    canonical = _absolute(request, url_path)
    img_url = image_endpoint(key, request, obj, config)
    brand = _first(config, ('company_name',)) or 'GRAVIOR'
    is_post = key.startswith('post-')
    json_ld = {
        '@context':'https://schema.org', '@type':'NewsArticle' if is_post else 'WebPage',
        'headline' if is_post else 'name': title,
        'description': desc, 'url':canonical,
    }
    if img_url:
        json_ld['image'] = img_url
    if is_post and obj is not None:
        json_ld['datePublished'] = obj.published_at.isoformat()
        json_ld['dateModified'] = obj.updated_at.isoformat()
        json_ld['publisher'] = {'@type':'Organization', 'name':brand}
    else:
        json_ld['isPartOf'] = {'@type':'WebSite', 'name':brand,
                              'url':_absolute(request, reverse('inicio:index'))}
    schema_json = json.dumps(json_ld,ensure_ascii=False).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    return {
        'key':key, 'title':title, 'description':desc,
        'social_title':social_title, 'social_description':social_description,
        'url':canonical, 'image_url':img_url, 'image_secure_url':img_url if img_url.startswith('https://') else '', 'image_alt':social_title,
        'site_name':brand, 'type':'article' if is_post else 'website',
        'published_time':obj.published_at.isoformat() if is_post and obj else '',
        'robots':'noindex, follow' if getattr(obj,'seo_noindex',False) else 'index, follow, max-image-preview:large',
        'schema_json':schema_json,
    }


def seo_context_processor(request):
    if request.path.startswith('/admin/') or request.path.startswith('/buzon/') or request.path.startswith('/seo/imagen/'):
        return {}
    key = key_from_request(request)
    if not key:
        return {}
    return {'seo':build_seo(request,explicit_key=key)}


def social_image_view(request, key):
    """Crea una vez por versión, guarda JPG optimizado y lo sirve a los scrapers."""
    if key not in PAGE_DATA and not key.startswith('post-'):
        raise Http404('Página SEO desconocida')
    obj = get_object(key)
    if key.startswith('post-') and obj is None:
        raise Http404('Artículo no publicado')
    config = apps.get_model('core','SiteConfiguration').objects.first()
    candidates = image_sources(key, obj, config)
    focus = (getattr(obj,'seo_focus_x',50)/100, getattr(obj,'seo_focus_y',50)/100) if obj else (0.5,0.5)
    from PIL import Image, ImageOps, UnidentifiedImageError
    from uuid import uuid4
    import os
    for source_idx in range(len(candidates)):
        candidate = usable_source([candidates[source_idx]])
        if not candidate:
            continue
        signature = social_signature(key, obj, config, candidate)
        cache = Path(settings.MEDIA_ROOT) / 'seo' / 'generated' / f'{signature}.jpg'
        if not cache.exists() or cache.stat().st_size == 0:
            try:
                if candidate['field']:
                    stream = candidate['field'].storage.open(candidate['field'].name, 'rb')
                else:
                    stream = open(candidate['path'], 'rb')
                with stream:
                    with Image.open(stream) as img:
                        img = ImageOps.exif_transpose(img)
                        img = ImageOps.fit(img, (IMAGE_WIDTH, IMAGE_HEIGHT), method=Image.Resampling.LANCZOS,
                                           centering=focus)
                        if img.mode in ('RGBA', 'LA') or (img.mode == 'P' and 'transparency' in img.info):
                            background = Image.new('RGB', img.size, (255,255,255))
                            background.paste(img, mask=img.convert('RGBA').getchannel('A'))
                            img = background
                        else:
                            img = img.convert('RGB')
                        cache.parent.mkdir(parents=True,exist_ok=True)
                        tmp = cache.with_name(f'.{signature}.{uuid4().hex}.jpg')
                        try:
                            img.save(tmp, format='JPEG', quality=84, optimize=True, progressive=True, subsampling=0)
                            os.replace(tmp, cache)
                        finally:
                            if tmp.exists():
                                tmp.unlink()
            except (UnidentifiedImageError, OSError, ValueError):
                continue  # Imagen ilegible: pasa al siguiente respaldo sin afectar la original.
        response = FileResponse(open(cache, 'rb'), content_type='image/jpeg')
        response['Cache-Control'] = 'public, max-age=3600'
        response['X-Content-Type-Options'] = 'nosniff'
        return response
    raise Http404('No hay imagen de portada utilizable')
