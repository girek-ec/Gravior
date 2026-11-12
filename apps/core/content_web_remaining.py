"""Bloques editoriales restantes de GRAVIOR; no altera modelos ni plantillas.

Nota: una fuente puede existir en Django aunque la maqueta pública todavía
no consuma el contenido. Los textos de cada sección lo indican expresamente.
"""


def build_remaining_pages(Page, Section, Source):
    S = Source
    E = Section
    P = Page
    return (
        P('calidad', 'Calidad y bioseguridad', 'calidad:index', (
            E('01', 'Cabecera', 'Título, mensaje principal e imagen de portada', (
                S('calidad.QualityPage', 'Portada de Calidad',
                  ('page_title', 'intro', 'main_image'), singleton=True,
                  image='main_image'),
            ), static_images=('gravior/quality/placeholder-hero.webp',)),
            E('02', 'Compromiso y respaldo', 'Texto institucional, fotografías y dos botones', (
                S('calidad.QualityPage', 'Presentación y compromiso de calidad',
                  ('intro_eyebrow', 'intro_heading', 'description',
                   'quality_commitment', 'biosecurity_approach',
                   'intro_image', 'decoration_image', 'proof_image',
                   'proof_highlight', 'proof_caption', 'cta_text', 'cta_url',
                   'secondary_cta_text', 'secondary_cta_url'), singleton=True,
                  image='intro_image'),
            ), static_images=('gravior/quality/placeholder-decoration.png',
                             'gravior/quality/placeholder-intro.webp',
                             'gravior/quality/placeholder-proof.png')),
            E('03', 'Áreas de calidad', 'Encabezado, tarjetas, imágenes e iconos', (
                S('calidad.QualityPage', 'Encabezado de las tarjetas',
                  ('cards_heading', 'cards_description'), singleton=True),
                S('calidad.QualityArea', 'Áreas publicadas',
                  ('name', 'description', 'card_description', 'image', 'icon_image',
                   'icon_class', 'link_url', 'order', 'is_active'), image='image'),
                S('calidad.QualityStep', 'Etapas relacionadas (modelo disponible)',
                  ('quality_area', 'number', 'title', 'description', 'order', 'is_active'),
                  badge='Registro existente; no se muestra en esta sección',
                  note='La plantilla actual de Calidad muestra tarjetas de áreas, no las etapas.'),
            ), static_images=('gravior/quality/placeholder-card.webp',
                             'gravior/quality/placeholder-icon.png')),
        )),
        P('productos', 'Productos', 'productos:index', (
            E('01', 'Portada de productos', 'Imagen del producto destacado y titular fijo', (
                S('productos.Product', 'Producto destacado que aporta la fotografía',
                  ('name', 'category', 'banner_image', 'main_image',
                   'is_featured', 'is_active', 'order'), image='banner_image',
                  note='La portada toma la imagen del primer producto destacado; el titular sigue fijo en HTML.'),
            ), static_text=('Los títulos «Productos» y «Soluciones avícolas...» están actualmente en HTML.',),
               note='La cabecera todavía no tiene un modelo de contenido propio.'),
            E('02', 'Propuesta de productos', 'Lista de seis mensajes a partir de las características', (
                S('productos.Product', 'Producto usado para la propuesta',
                  ('name', 'summary', 'application', 'benefits', 'is_featured'),
                  note='La vista toma hasta seis títulos de características del producto destacado y completa con frases fijas.'),
                S('productos.ProductFeature', 'Características que nutren los mensajes',
                  ('product', 'title', 'description', 'order', 'is_active')),
            ), static_text=('El título «Nuestra propuesta de productos» está fijo.',),
               note='Las frases de respaldo proceden del código de la vista; no hay un editor dedicado para esas seis frases.'),
            E('03', 'Catálogo comercial', 'Categorías, tarjetas, características y documentos', (
                S('productos.ProductCategory', 'Categorías y filtro',
                  ('name', 'description', 'order', 'is_active')),
                S('productos.Product', 'Productos publicados',
                  ('category', 'name', 'brand', 'reference', 'summary',
                   'description', 'main_image', 'card_side_image', 'application',
                   'benefits', 'inquiry_button_text', 'is_featured', 'is_active', 'order'),
                  image='main_image'),
                S('productos.ProductFeature', 'Características por producto',
                  ('product', 'title', 'description', 'order', 'is_active')),
                S('productos.ProductDocument', 'Documentos descargables',
                  ('product', 'title', 'document_type', 'file', 'order', 'is_active')),
            ), note='Las fichas de detalle por slug son rutas pendientes; la lista de productos sí usa registros reales.'),
        )),
        P('instalaciones', 'Instalaciones', 'infraestructura:index', (
            E('01', 'Portada de instalaciones', 'Titular e imagen de cabecera todavía fijos',
              static_text=('«Instalaciones» y subtítulo de la cabecera fijos en HTML.',),
              note='Pendiente: campo editable para la imagen de portada. Actualmente usa una imagen de ejemplo.'),
            E('02', 'Presentación de infraestructura', 'Fotografías, texto y botones fijos',
              static_text=('Los dos textos y botones actuales están escritos en la plantilla.',),
              note='Pendiente de conexión editorial a un modelo de página.'),
            E('03', 'Franja de respaldo', 'Frase e imágenes decorativas provisionales',
              note='La franja es estática y usa recursos externos de ejemplo.'),
            E('04', 'Áreas de infraestructura', 'Catálogo de instalaciones existente en Django', (
                S('infraestructura.FacilityCategory', 'Categorías de instalaciones',
                  ('name', 'order', 'is_active'),
                  badge='Modelo disponible; plantilla pendiente de conectar'),
                S('infraestructura.Facility', 'Instalaciones y fotografías',
                  ('category', 'title', 'summary', 'description', 'main_image',
                   'public_location', 'video_url', 'is_featured', 'order', 'is_active'),
                  image='main_image', badge='Modelo disponible; plantilla pendiente de conectar'),
                S('infraestructura.FacilityGallery', 'Galería de fotografías',
                  ('facility', 'image', 'caption', 'order', 'is_active'), image='image',
                  badge='Modelo disponible; plantilla pendiente de conectar'),
            ), note='La vista consulta las instalaciones, pero el HTML de esta sección todavía muestra tarjetas de ejemplo; NO refleja nuevos registros automáticamente.'),
            E('05', 'Infraestructura con propósito', 'Argumentos, imágenes y botones',
              static_text=('Contenido actual fijo en HTML.',),
              note='Pendiente de edición desde el panel.'),
            E('06', 'Mensajes y atributos', 'Franja de cuatro conceptos',
              static_text=('Eficiencia productiva; Infraestructura; Procesos seguros; Respaldo técnico.',),
              note='Los conceptos son decorativos y fijos en la plantilla.'),
            E('07', 'Cierre y equipo', 'Banner final de instalaciones',
              note='Imagen de fondo y texto final pendientes de conectar al administrador.'),
        )),
        P('equipo', 'Equipo', 'equipo:index', (
            E('01', 'Cabecera del equipo', 'Titular e imagen fija de la portada',
              note='La cabecera aún utiliza una imagen de ejemplo y un título fijo.'),
            E('02', 'Presentación del equipo', 'Textos corporativos y fotografía decorativa',
              static_text=('Presentación institucional escrita en HTML.',),
              note='Esta sección no está vinculada todavía a una configuración editable.'),
            E('03', 'Integrantes', 'Fichas y fotografías de miembros reales', (
                S('equipo.TeamMember', 'Miembros registrados del equipo',
                  ('name', 'position', 'specialty', 'short_bio', 'biography', 'photo',
                   'email', 'phone', 'linkedin_url', 'is_featured', 'order', 'is_active'),
                  image='photo', badge='Modelo disponible; plantilla pendiente de conectar',
                  note='La vista ya prepara lead_member y other_members, pero la maqueta pública sigue con perfiles provisionales.'),
            ), note='NO se deben publicar como auténticos los perfiles de demostración del HTML.'),
        )),
        P('aliados', 'Aliados', 'aliados:index', (
            E('01', 'Cabecera de aliados', 'Titular e imagen de portada',
              note='La fotografía y los títulos siguen siendo estáticos.'),
            E('02', 'Nuestra red de aliados', 'Introducción, decoración y CTA',
              note='Los textos e imágenes de esta sección permanecen fijos en HTML.'),
            E('03', 'Aliados estratégicos', 'Fichas, logotipos y vínculos oficiales', (
                S('aliados.Partner', 'Aliados registrados',
                  ('name', 'alliance_type', 'description', 'logo', 'image',
                   'website', 'is_featured', 'order', 'is_active'), image='logo',
                  badge='Modelo disponible; plantilla pendiente de conectar',
                  note='La vista obtiene partners y carousel_partners, pero el HTML aún tiene tarjetas de demostración.'),
            ), note='Publicar solamente aliados confirmados; Cobb debe figurar como aliado genético, no como competidor.'),
        )),
        P('actualidad', 'Actualidad', 'actualidad:index', (
            E('01', 'Portada de actualidad', 'Título, subtítulo y fondo',
              note='Título e imagen de demostración fijos en HTML.'),
            E('02', 'Presentación editorial', 'Introducción y botones',
              note='Bloque introductorio fijo en la plantilla.'),
            E('03', 'Listado de noticias', 'Categorías, publicaciones y fotografías', (
                S('actualidad.PostCategory', 'Categorías de publicación',
                  ('name', 'order', 'is_active')),
                S('actualidad.Post', 'Artículos y novedades',
                  ('category', 'title', 'excerpt', 'content', 'main_image',
                   'thumbnail', 'author', 'published_at', 'is_featured', 'is_published'),
                  image='thumbnail', badge='Modelo disponible; plantilla pendiente de conectar',
                  note='El ListView filtra noticias publicadas, pero las tarjetas actuales de la página son HTML fijo.'),
            ), note='Los enlaces al detalle del artículo ya existen como ruta; no publicar información de ejemplo.'),
        )),
        P('contacto', 'Contacto', 'contacto:index', (
            E('01', 'Cabecera de contacto', 'Título e imagen provisional',
              note='La cabecera es fija y muestra una fotografía externa de demostración.'),
            E('02', 'Canales comerciales', 'Pestañas para consultas y canales', (
                S('core.SiteConfiguration', 'Datos generales de la empresa',
                  ('company_name', 'phone', 'main_email', 'whatsapp_number',
                   'address', 'city', 'province', 'country'), singleton=True,
                  badge='Datos generales; pestañas pendientes de conexión'),
                S('core.CorporateEmail', 'Correos corporativos',
                  ('label', 'email', 'email_type', 'order', 'is_active'),
                  badge='Modelo disponible; pestañas pendientes de conectar'),
            ), note='No mostrar como válidos «Correo por configurar» ni «Teléfono por configurar»; esos textos continúan fijos en la plantilla.'),
            E('03', 'Franja de separación', 'Imagen de fondo decorativa',
              note='Actualmente utiliza imagen externa de ejemplo; pendiente de reemplazar.'),
            E('04', 'Formulario de contacto', 'Motivos y mensajes recibidos', (
                S('contacto.ContactReason', 'Motivos del selector del formulario',
                  ('name', 'order', 'is_active')),
            ), note='El formulario ya guarda mensajes, usa antispam y valida los datos. El buzón interno sigue funcionando.'),
            E('05', 'Mapa y ubicación', 'Ubicación corporativa y botones de contacto', (
                S('core.SiteConfiguration', 'Ubicación y datos públicos',
                  ('company_name', 'address', 'city', 'province', 'country',
                   'google_maps_url', 'google_maps_embed_url', 'phone'), singleton=True),
            ), note='La ubicación pública ya toma datos de SiteConfiguration; se conserva id="mapa-contacto" para los enlaces de la web.'),
        )),
    )
