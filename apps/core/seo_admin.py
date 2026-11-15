"""SEO de cada página dentro de su formulario Django Admin, con miniaturas reales."""
from django.contrib import admin
from django.utils.html import format_html, format_html_join

from .seo import PAGE_DATA, auto_texts, image_endpoint, image_sources, key_for_model, usable_source


class SEOAdminMixin:
    """Conserva los fieldsets originales; agrega una sola sección SEO sin panel paralelo."""
    _seo_readonly = ('seo_origen_y_resultado', 'seo_textos_automaticos', 'seo_tarjeta_social')

    def get_readonly_fields(self, request, obj=None):
        return tuple(dict.fromkeys((*super().get_readonly_fields(request, obj), *self._seo_readonly)))

    def get_fieldsets(self, request, obj=None):
        original = super().get_fieldsets(request, obj)
        result = []
        seo_names = {'seo_title','seo_description','seo_social_title','seo_social_description',
                     'seo_image','seo_focus_x','seo_focus_y','seo_noindex'}
        for title, opts in original:
            fields = opts.get('fields', ())
            used = {name for row in fields for name in (row if isinstance(row,(tuple,list)) else (row,))}
            if 'SEO' in (title or '').upper() and used and used.issubset(seo_names):
                continue  # Reemplaza únicamente la caja SEO antigua; preserva el contenido editorial.
            result.append((title, opts))
        key = key_for_model(obj) if obj else ''
        if not key:
            key = {
                'inicio.HomePageContent':'inicio','empresa.AboutPage':'nosotros',
                'genetica.GeneticsPage':'genetica','calidad.QualityPage':'calidad',
                'productos.ProductCatalogSEO':'productos',
                'infraestructura.FacilityPage':'instalaciones','equipo.TeamPage':'equipo',
                'aliados.PartnerPage':'aliados','actualidad.NewsPage':'actualidad',
                'actualidad.Post':'post','contacto.ContactPage':'contacto',
            }.get(self.model._meta.label,'')
        code = {
            'inicio':'IN','nosotros':'NO','genetica':'GE','calidad':'CA',
            'productos':'PR','instalaciones':'IN','equipo':'EQ','aliados':'AL',
            'actualidad':'AC','post':'AC','contacto':'CO',
        }.get(key,'SEO')
        result.append((f'{code}-SEO · Metadatos de la página y redes sociales', {
            'description': 'Metadatos de ESTA PÁGINA. Arriba ves los valores que se publicarán. Los campos opcionales permiten personalizarlos; si están vacíos, siguen actualizándose desde el contenido real.',
            'fields': (
                'seo_textos_automaticos',
                'seo_title','seo_description',
                'seo_social_title','seo_social_description',
                'seo_image',('seo_focus_x','seo_focus_y'),
                'seo_origen_y_resultado',
                'seo_tarjeta_social',
                'seo_noindex',
            ),
        }))
        return tuple(result)

    def _page_key(self, obj):
        return key_for_model(obj) if obj else {
            'inicio.HomePageContent':'inicio','empresa.AboutPage':'nosotros',
            'genetica.GeneticsPage':'genetica','calidad.QualityPage':'calidad',
            'productos.ProductCatalogSEO':'productos','infraestructura.FacilityPage':'instalaciones',
            'equipo.TeamPage':'equipo','aliados.PartnerPage':'aliados','actualidad.NewsPage':'actualidad',
            'contacto.ContactPage':'contacto',
        }.get(self.model._meta.label, '')

    def get_form(self, request, obj=None, change=False, **kwargs):
        """Muestra los textos efectivos como ejemplos, sin guardarlos como override fijo.

        Una personalización solo existe cuando el usuario escribe y guarda el campo;
        así los textos automáticos continúan reaccionando a cambios editoriales.
        """
        form = super().get_form(request, obj, change=change, **kwargs)
        from apps.core.models import SiteConfiguration
        key = self._page_key(obj)
        if key:
            try:
                title, desc = auto_texts(key, obj, SiteConfiguration.objects.first())
            except (LookupError, ValueError):
                title, desc = '', ''
            samples = {
                'seo_title': title,
                'seo_description': desc,
                'seo_social_title': getattr(obj, 'seo_title', '') or title,
                'seo_social_description': getattr(obj, 'seo_description', '') or desc,
            }
            for name, example in samples.items():
                if name not in form.base_fields:
                    continue
                field = form.base_fields[name]
                field.widget.attrs['placeholder'] = example
                field.widget.attrs['class'] = (field.widget.attrs.get('class', '') + ' gravior-seo-override').strip()
                field.help_text = ('Opcional: deja vacío para mantener el valor automático mostrado arriba. '
                                   'Escribe aquí solamente si deseas sustituirlo.')
                if name.endswith('_description'):
                    field.widget.attrs['rows'] = 2
        return form

    @admin.display(description='Metadatos reales que se publican · vista actual')
    def seo_textos_automaticos(self, obj):
        from apps.core.models import SiteConfiguration
        config = SiteConfiguration.objects.first()
        auto_title, auto_desc = auto_texts(self._page_key(obj), obj, config)
        seo_title = (getattr(obj, 'seo_title', '') or '').strip() if obj else ''
        seo_desc = (getattr(obj, 'seo_description', '') or '').strip() if obj else ''
        social_title = (getattr(obj, 'seo_social_title', '') or '').strip() if obj else ''
        social_desc = (getattr(obj, 'seo_social_description', '') or '').strip() if obj else ''
        final_title, final_desc = seo_title or auto_title, seo_desc or auto_desc
        final_social_title = social_title or final_title
        final_social_desc = social_desc or final_desc
        return format_html(
            '<div class="gravior-seo-values">'
            '<div class="gravior-seo-value"><div class="gravior-seo-value-label">Título SEO que se publica · {}</div>'
            '<input type="text" readonly value="{}" aria-label="Título SEO publicado"></div>'
            '<div class="gravior-seo-value"><div class="gravior-seo-value-label">Descripción SEO que se publica · {}</div>'
            '<textarea readonly rows="2" aria-label="Descripción SEO publicada">{}</textarea></div>'
            '<div class="gravior-seo-value gravior-seo-value-secondary"><div class="gravior-seo-value-label">Título para redes · {}</div>'
            '<input type="text" readonly value="{}" aria-label="Título publicado en redes"></div>'
            '<div class="gravior-seo-value gravior-seo-value-secondary"><div class="gravior-seo-value-label">Descripción para redes · {}</div>'
            '<textarea readonly rows="2" aria-label="Descripción publicada en redes">{}</textarea></div>'
            '<p class="gravior-seo-note">Los valores anteriores son los efectivos del registro guardado. '
            'Para personalizar uno, escribe en su campo opcional y guarda; para volver al automático, borra el campo y guarda.</p>'
            '</div>',
            'PERSONALIZADO' if seo_title else 'AUTOMÁTICO', final_title,
            'PERSONALIZADO' if seo_desc else 'AUTOMÁTICO', final_desc,
            'PERSONALIZADO' if social_title else 'SEO RESUELTO', final_social_title,
            'PERSONALIZADO' if social_desc else 'SEO RESUELTO', final_social_desc,
        )

    @admin.display(description='Miniaturas · Cabecera MEDIA / Respaldo STATIC / Social generado')
    def seo_origen_y_resultado(self, obj):
        from apps.core.models import SiteConfiguration
        key = self._page_key(obj)
        if not key:
            return 'Guarda el artículo para habilitar su URL y la miniatura social.'
        config = SiteConfiguration.objects.first()
        source_list = image_sources(key, obj, config)
        # Fotografías de origen en paralelo; incluye el respaldo STATIC incluso con MEDIA activo.
        cards = []
        for label in ('MEDIA','STATIC','PERSONALIZADA'):
            candidates = [s for s in source_list if s[0] == label]
            origin = usable_source(candidates) if candidates else None
            if origin:
                cards.append((label, origin['url'], origin['label']))
            else:
                cards.append((label, '', 'Sin archivo cargado' if label != 'STATIC' else 'Respaldo no disponible'))
        generated = image_endpoint(key, obj=obj, config=config)
        cards.append(('REDES · 1200 × 630', generated, 'JPG recortado y comprimido automáticamente'))
        pieces=[]
        for name,url,desc in cards:
            if url:
                tile = format_html('<a target="_blank" rel="noopener" href="{}">'
                                   '<img src="{}" alt="{}" loading="lazy" '
                                   'style="width:100%;height:112px;object-fit:contain;background:#ededed;border-radius:5px"></a>',url,url,name)
            else:
                tile = format_html('<div style="height:112px;padding:35px 6px;box-sizing:border-box;background:#eee;color:#555;text-align:center">Sin imagen</div>')
            pieces.append((name,tile,desc))
        rows = format_html_join('',
            '<div class="gravior-seo-thumb">'
            '<strong style="font-size:12px">{}</strong><div style="margin:5px 0">{}</div>'
            '<span style="font-size:11px;color:var(--body-quiet-color,#666)">{}</span></div>', pieces)
        return format_html('<div class="gravior-seo-thumbs">{}</div>', rows)

    @admin.display(description='Vista previa del enlace en redes sociales')
    def seo_tarjeta_social(self, obj):
        from apps.core.models import SiteConfiguration
        key = self._page_key(obj)
        if not key:
            return 'Guarda el artículo para obtener su enlace público.'
        config = SiteConfiguration.objects.first()
        auto_title,auto_desc = auto_texts(key,obj,config)
        title = getattr(obj,'seo_social_title','') or getattr(obj,'seo_title','') or auto_title
        desc = getattr(obj,'seo_social_description','') or getattr(obj,'seo_description','') or auto_desc
        link = (obj.get_absolute_url() if key.startswith('post-') else __import__('django.urls',fromlist=['reverse']).reverse(PAGE_DATA[key][0]))
        return format_html('<div class="gravior-seo-social-card">'
                           '<div style="font-size:11px;color:#777">{} · Vista previa del contenido guardado</div>'
                           '<strong style="display:block;font-size:17px;margin-top:5px">{}</strong>'
                           '<div style="font-size:13px;margin-top:4px">{}</div>'
                           '<div style="font-size:11px;color:#777;margin-top:6px">{}</div></div>',
                           config.company_name if config else 'GRAVIOR', title, desc, link)
