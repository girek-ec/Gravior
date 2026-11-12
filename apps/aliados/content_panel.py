"""Reemplaza el mapa provisional de Aliados por los tres editores reales."""
def build_partner_page(Page, Section, Source):
    P, E, S = Page, Section, Source
    return P('aliados', 'Aliados', 'aliados:index', (
        E('01', 'Portada de aliados', 'Títulos y fotografía principal', (
            S('aliados.PartnerPage', 'AL-01 · Portada', ('page_title', 'hero_heading', 'hero_image'), singleton=True, image='hero_image'),
        ), static_images=('gravior/partners/hero-default.webp',), note='Con imagen vacía, se utiliza el respaldo estático.'),
        E('02', 'Presentación de aliados', 'Fotografías, textos, botones y franja de respaldo', (
            S('aliados.PartnerPage', 'AL-02 · Presentación', ('decoration_image', 'intro_image', 'intro_eyebrow', 'intro_heading', 'intro_description', 'primary_button_text', 'primary_button_url', 'secondary_button_text', 'secondary_button_url', 'proof_image', 'proof_highlight', 'proof_caption'), singleton=True, image='intro_image'),
        ), static_images=('gravior/partners/intro-default.webp','gravior/partners/decoration-default.webp','gravior/partners/proof-default.webp'), note='Fotografías opcionales. El logo de un aliado no se utiliza como sello institucional.'),
        E('03', 'Aliados estratégicos', 'Tarjetas, logos oficiales y enlaces autorizados', (
            S('aliados.PartnerPage', 'AL-03 · Encabezado', ('cards_heading', 'cards_description'), singleton=True),
            S('aliados.Partner', 'Registros activos de aliados', ('name', 'alliance_type', 'description', 'website', 'logo', 'image', 'order', 'is_active', 'is_featured'), image='logo', note='Se muestran únicamente los aliados activos; no hay tarjetas de ejemplo.'),
        ), static_images=('gravior/partners/card-default.webp',), note='Los logotipos son opcionales, se optimizan en WebP sin pérdida y no se deforman.'),
    ))
