"""Panel editorial Actualidad: tres secciones reales y acceso a las publicaciones."""
def build_news_page(Page, Section, Source):
    P, E, S = Page, Section, Source
    return P('actualidad', 'Actualidad', 'actualidad:index', (
        E('01', 'Portada de Actualidad', 'Títulos y fotografía principal', (
            S('actualidad.NewsPage', 'AC-01 · Cabecera', ('page_title', 'hero_heading', 'hero_image'), singleton=True, image='hero_image'),
        ), static_images=('gravior/news/hero-default.webp',), note='Sin fotografía cargada se usa un respaldo estático.'),
        E('02', 'Presentación de Actualidad', 'Fotografías, textos, enlaces y sello', (
            S('actualidad.NewsPage', 'AC-02 · Presentación', ('decoration_image', 'intro_image', 'intro_eyebrow', 'intro_heading', 'intro_description', 'primary_button_text', 'primary_button_url', 'secondary_button_text', 'secondary_button_url', 'proof_image', 'proof_highlight', 'proof_caption'), singleton=True, image='intro_image'),
        ), static_images=('gravior/news/intro-default.webp', 'gravior/news/decoration-default.webp', 'gravior/news/proof-default.webp'), note='Imágenes opcionales; el primer botón enlaza al listado de noticias por defecto.'),
        E('03', 'Noticias y artículos', 'Tarjetas reales, categorías, fechas y publicación', (
            S('actualidad.NewsPage', 'AC-03 · Encabezado', ('cards_heading', 'cards_description'), singleton=True),
            S('actualidad.PostCategory', 'Categorías', ('name', 'order', 'is_active')),
            S('actualidad.Post', 'Noticias y artículos', ('title', 'category', 'excerpt', 'main_image', 'thumbnail', 'author', 'published_at', 'is_published'), image='thumbnail', note='Solo aparecen noticias publicadas, con fecha vigente y categoría activa.'),
        ), static_images=('gravior/news/card-default.webp',), note='Los enlaces conducen a cada noticia, nunca a una página ficticia.'),
    ))
