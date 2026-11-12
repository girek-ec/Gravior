"""Secciones de Instalaciones registradas en el Panel de Contenido Web."""
def build_facility_page(Page, Section, Source):
    P, E, S = Page, Section, Source
    return P('instalaciones', 'Instalaciones', 'infraestructura:index', (
        E('01', 'Portada de instalaciones', 'Textos e imagen principal editables', (
            S('infraestructura.FacilityPage', 'IN-01 · Portada', ('page_title', 'hero_heading', 'hero_image'), singleton=True, image='hero_image'),
        ), static_images=('gravior/facilities/hero.webp',), note='La imagen subida tiene prioridad; si se deja vacía, se usa static.'),
        E('02', 'Presentación de infraestructura', 'Fotografías, descripción, botones y video', (
            S('infraestructura.FacilityPage', 'IN-02 · Presentación', ('intro_eyebrow', 'intro_heading', 'intro_description', 'intro_image', 'intro_decoration_image', 'intro_cta_text', 'intro_cta_url', 'intro_video_text', 'intro_video_url'), singleton=True, image='intro_image'),
        ), static_images=('gravior/facilities/intro-main.webp', 'gravior/facilities/intro-decoration.webp'), note='El botón de video aparece solo cuando se configura una URL oficial.'),
        E('03', 'Franja de respaldo', 'Frases, sello e imagen decorativa', (
            S('infraestructura.FacilityPage', 'IN-03 · Franja', ('strip_text', 'strip_highlight', 'strip_icon_image', 'strip_decoration_image'), singleton=True, image='strip_icon_image'),
        ), static_images=('gravior/facilities/strip-icon.webp', 'gravior/facilities/strip-decoration.webp')),
        E('04', 'Áreas de infraestructura', 'Encabezado, tarjetas e imágenes de instalaciones', (
            S('infraestructura.FacilityPage', 'IN-04 · Encabezado', ('cards_heading', 'cards_description'), singleton=True),
            S('infraestructura.FacilityCategory', 'Categorías', ('name', 'order', 'is_active')),
            S('infraestructura.Facility', 'Instalaciones publicadas', ('category', 'title', 'summary', 'description', 'main_image', 'icon_image', 'public_location', 'video_url', 'is_featured', 'order', 'is_active'), image='main_image'),
            S('infraestructura.FacilityGallery', 'Fotografías adicionales del registro', ('facility', 'image', 'caption', 'order', 'is_active'), image='image', note='Fotografías adicionales conservadas para futuras galerías; no se inventan datos visuales.'),
        ), static_images=('gravior/facilities/card-default.webp', 'gravior/facilities/card-icon.webp'), note='Solo se muestran las instalaciones activas con categoría activa. Sin registros, no aparecen tarjetas ficticias.'),
        E('05', 'Infraestructura con propósito', 'Textos, imagen central, enlace y acordeón', (
            S('infraestructura.FacilityPage', 'IN-05 · Presentación', ('purpose_eyebrow', 'purpose_heading', 'purpose_description', 'purpose_cta_text', 'purpose_cta_url', 'purpose_figure_image', 'purpose_decoration_image'), singleton=True, image='purpose_figure_image'),
            S('infraestructura.FacilityAccordionItem', 'Puntos del acordeón', ('title', 'description', 'icon_class', 'order', 'is_active')),
        ), static_images=('gravior/facilities/purpose-decoration.webp', 'gravior/facilities/purpose-figure.webp'), note='Se muestran hasta seis argumentos activos. Sin registros no se publican textos inventados.'),
        E('06', 'Indicadores verificados', 'Solo cifras aprobadas por GRAVIOR', (
            S('infraestructura.FacilityMetric', 'Indicadores autorizados', ('label', 'value', 'suffix', 'order', 'is_active')),
        ), note='Si no cargas cifras verificadas, la franja de contadores permanece oculta. No se usan las antiguas cifras de demostración.'),
        E('07', 'Cierre y equipo', 'Fotografía panorámica, mensaje y botón de contacto', (
            S('infraestructura.FacilityPage', 'IN-07 · Banner final', ('closing_decoration_image', 'closing_banner_image', 'closing_icon_image', 'closing_heading', 'closing_cta_text', 'closing_cta_url'), singleton=True, image='closing_banner_image'),
        ), static_images=('gravior/facilities/closing-decoration.webp', 'gravior/facilities/closing-banner.webp', 'gravior/facilities/closing-icon.webp')),
    ))
