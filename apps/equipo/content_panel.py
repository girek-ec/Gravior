"""Integra EQ-01 a EQ-03 en Contenido Web sin modificar otras páginas."""
def build_team_page(Page, Section, Source):
    P, E, S = Page, Section, Source
    return P('equipo', 'Equipo', 'equipo:index', (
        E('01', 'Portada del equipo', 'Título, mensaje y fotografía de cabecera', (
            S('equipo.TeamPage', 'EQ-01 · Portada', ('page_title', 'hero_heading', 'hero_image'), singleton=True, image='hero_image'),
        ), static_images=('gravior/team/hero-default.webp',), note='Si no subes una imagen se utiliza la fotografía avícola estática.'),
        E('02', 'Presentación del equipo', 'Título, fotografía circular y argumentos de confianza', (
            S('equipo.TeamPage', 'EQ-02 · Presentación', ('intro_heading', 'intro_decoration_image', 'intro_round_image', 'intro_callout_title', 'intro_callout_description'), singleton=True, image='intro_round_image'),
        ), static_images=('crafto/gravior/about/about-team-icon.webp',), note='No se utilizan firmas personales de demostración.'),
        E('03', 'Integrantes del equipo', 'Perfil principal, tarjetas reales y contacto', (
            S('equipo.TeamPage', 'EQ-03 · Presentación y CTA', ('section_decoration_image', 'contact_cta_text', 'contact_cta_url'), singleton=True, image='section_decoration_image'),
            S('equipo.TeamMember', 'Miembros activos del equipo', ('name', 'position', 'specialty', 'short_bio', 'photo', 'linkedin_url', 'is_team_lead', 'is_featured', 'order', 'is_active'), image='photo', note='Equipo principal y destacados de Inicio son decisiones independientes. Publicar solo perfiles autorizados.'),
        ), static_images=('gravior/team/profile-default.webp', 'gravior/team/decoration-default.webp'), note='Sin miembros activos no se inventan personas ni datos; las fotos son opcionales.'),
    ))
