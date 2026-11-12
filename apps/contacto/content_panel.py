"""Fuentes del panel por secciones para Contacto."""
def build_contact_page(Page, Section, Source):
    P, E, S = Page, Section, Source
    return P('contacto', 'Contacto', 'contacto:index', (
        E('01', 'Portada', 'Título, subtítulo y fotografía', (
            S('contacto.ContactPage', 'CO-01 · Portada', ('page_title', 'hero_heading', 'hero_image'), singleton=True, image='hero_image'),
        ), static_images=('gravior/contact/hero-default.webp',)),
        E('02', 'Canales de atención', 'Pestañas dinámicas, datos públicos e imágenes', (
            S('contacto.ContactPage', 'CO-02 · Franja tipográfica', ('marquee_text',), singleton=True),
            S('contacto.ContactChannel', 'Canales de atención', ('name', 'heading', 'description', 'email', 'phone', 'tab_image', 'tab_decoration_image', 'button_text', 'button_url', 'order', 'is_active'), image='tab_image', note='Los canales inactivos no aparecen en la web.'),
        ), static_images=('gravior/contact/tab-default.webp', 'gravior/contact/tab-decoration-default.webp'), note='No se mostrarán canales ficticios o datos de contacto por configurar.'),
        E('03', 'Banner intermedio', 'Fotografía de fondo parallax', (
            S('contacto.ContactPage', 'CO-03 · Fotografía de banner', ('section_background_image',), singleton=True, image='section_background_image'),
        ), static_images=('gravior/contact/banner-default.webp',)),
        E('04', 'Formulario de contacto', 'Encabezado, imagen decorativa y formulario seguro', (
            S('contacto.ContactPage', 'CO-04 · Encabezado y decoración', ('form_heading', 'form_decoration_image'), singleton=True, image='form_decoration_image'),
            S('contacto.ContactReason', 'Motivos disponibles en el formulario', ('name', 'order', 'is_active')),
        ), static_images=('gravior/contact/form-decoration-default.webp',), note='No se altera el formulario, CSRF, honeypot, límites de envíos ni el buzón de llegada.'),
        E('05', 'Ubicación y mapa', 'Mapa público y contacto general', (
            S('contacto.ContactPage', 'CO-05 · Etiquetas del mapa', ('map_eyebrow', 'map_button_text', 'map_phone_prompt'), singleton=True),
            S('core.SiteConfiguration', 'Ubicación y teléfono corporativos', ('company_name', 'address', 'city', 'province', 'country', 'google_maps_url', 'phone'), singleton=True, note='Configuración global compartida con el resto de la web.'),
        ), note='El mapa solo aparece con una ubicación configurada en Configuración general.'),
    ))
