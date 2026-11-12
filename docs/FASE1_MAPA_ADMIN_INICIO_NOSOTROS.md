# GRAVIOR — Fase 1: mapa visual de contenidos en Django Admin

## Propósito

Facilitar la carga de los contenidos de Inicio y Nosotros **en el mismo orden en que aparecen en la web**, distinguiendo los datos editables en Django de los textos y recursos `static/` que todavía requieren ajustes en la plantilla.

## Qué se modifica

- `apps/core/admin_site.py`: nueva URL del administrador `admin/mapa-contenidos/` y un enlace destacado en la página inicial del Admin.
- `apps/core/content_map.py`: inventario en el orden visual IN-01 a IN-09 y NO-01 a NO-07, y elementos globales GL-01 y GL-02.
- `templates/admin/gravior_index.html`, `templates/admin/gravior_content_map.html`, `templates/admin/includes/gravior_section_card.html`: panel con enlaces al modelo correspondiente, origen de fotos y archivos estáticos.
- `apps/inicio/admin.py`: nombres de grupos IN-01, IN-04 y IN-07; los formularios conservan sus campos.
- `apps/empresa/admin.py`: nombres NO-01 a NO-07 con advertencias de campos compartidos; NO-06 se administra en Indicadores.
- `templates/gravior/nosotros.html`: identificadores `gravior-nosotros-01` ... `gravior-nosotros-07` y comentarios de localización para navegar con `#`.

**Sin migraciones ni cambios de modelos/base de datos.** No se modifica el aspecto de Inicio ni Nosotros ni las animaciones Crafto.

## Cómo instalar el parche

1. Haz un respaldo o commit de tu proyecto local (incluye las plantillas si están modificadas desde la fecha del ZIP).
2. Copia los archivos del paquete `Gravior/` a las mismas rutas de tu proyecto, fusionando carpetas. **No reemplaces la carpeta entera** del proyecto.
3. Si seguiste modificando `nosotros.html` o los archivos `admin.py` después de preparar `Gravior(3).zip`, compara las diferencias en PyCharm antes de sobrescribir y conserva tus cambios recientes.
4. En la terminal de PyCharm (venv activo) ejecuta:

   ```powershell
   python manage.py check
   python manage.py runserver
   ```

5. Inicia sesión en `http://localhost:8000/admin/` y presiona **Abrir mapa de contenidos por sección** o accede directamente a:

   `http://localhost:8000/admin/mapa-contenidos/`

6. Para ubicar un bloque en la web, pulsa **Ver sección en la web**. Para llenar un registro, usa el enlace **Administrar...** que aparece debajo.

## Cómo leer el mapa

- **DINÁMICO**: campo de un modelo. Se carga desde el Admin en `media/` cuando es imagen.
- **ESTÁTICO**: etiqueta, imagen, video o enlace escrito en la plantilla; **no aparecerá como campo editable en el Admin**.
- **PENDIENTE DE CONECTAR**: hay un modelo disponible o hace falta uno, pero el HTML todavía muestra ejemplos escritos a mano.
- **Comprobación en static/**: el mapa verifica en el proyecto si los recursos estáticos identificados existen.
- **Compartido**: cambiarlo afecta varias páginas (por ejemplo, `AboutPage.intro` y `main_image` sirven tanto a NO-01 como a IN-03).

## Orden de carga propuesto: INICIO

| Código | Bloque web | Administrador / situación |
|---|---|---|
| IN-01 | Portada / slider | Slider principal · `HeroSlide` |
| IN-02 | Franja animada | HTML fijo |
| IN-03 | Sobre GRAVIOR | `AboutPage` + imagen/etiquetas/video estáticos |
| IN-04 | Por qué GRAVIOR / cifras | `Differential`, `Statistic` + isotipo/imagen estáticos |
| IN-05 | Soluciones / pestañas | `GeneticLine` + `Product` + `QualityArea` seleccionados en `solution_tabs()` |
| IN-06 | Conocimiento aplicado | `QualityArea` + fotos/video/títulos estáticos |
| IN-07 | Proceso de trabajo | `ProcessStep` + CTA `home_process` |
| IN-08 | Equipo técnico / lema animado | **HTML estático**: la vista consulta `featured_team`, pero la plantilla no lo utiliza |
| IN-09 | Testimonios | HTML con datos provisionales (no publicar) |

## Orden de carga propuesto: NOSOTROS

| Código | Bloque web | Administrador / situación |
|---|---|---|
| NO-01 | Cabecera | `AboutPage.page_title`, `intro`, `main_image` |
| NO-02 | Nuestra visión | `AboutPage` · visión, propuesta, video, foto secundaria |
| NO-03 | Propósito | `AboutPage.purpose`; si está vacío no aparece |
| NO-04 | Lo que hacemos | `AboutPage.work_*` y tarjetas `CorporateValue` |
| NO-05 | Por qué GRAVIOR | `AboutPage.why_*`, `Differential`, CTA `about_contact` |
| NO-06 | Indicadores | `Statistic` con `show_about=True` |
| NO-07 | Banner Equipo | `AboutPage.team_*`, `SiteConfiguration.isotype` |

## Hallazgos críticos para la siguiente fase

1. La plantilla `index.html` utiliza perfiles falsos de especialistas en IN-08. Deben enlazarse a `TeamMember` destacados o ocultarse mientras no existan datos reales.
2. Las tarjetas de testimonios IN-09 son texto e imágenes de ejemplo; no representan testimonios autorizados.
3. IN-03 contiene un video de YouTube fijo; aunque existe `AboutPage.corporate_video_url`, la plantilla de Inicio todavía no lo usa.
4. IN-05 combina automáticamente contenidos de tres modelos hasta cinco pestañas. No hay registro independiente `SolutionTab`.
5. La galería Instagram del `footer.html` contiene seis enlaces/imágenes genéricos fijos.
6. **Importante:** en el ZIP revisado no aparecen varios fallbacks de `static/crafto/images/gravior/about/` (la carpeta contiene referencias en HTML pero faltan esos archivos). El mapa marca los recursos no encontrados. Si `AboutPage` tiene fotos cargadas en `media/`, la web puede seguir mostrando esas fotos; verifica los fallbacks antes de publicar.

## Comienzo práctico: IN-01

- Abrir **Mapa de contenidos > Inicio > IN-01 > Administrar slides**.
- Por cada diapositiva revisar `highlight_text`, `eyebrow`, `title`, `description`, `desktop_image`, CTA, `order` y `is_active`.
- Confirmar que cada imagen es real o material visual autorizado de GRAVIOR y que el botón lleva a su destino correcto.
- Guardar y comprobar `http://localhost:8000/#gravior-inicio-01` en escritorio y móvil.
- Continuar IN-02 después de aprobar IN-01.

## Validaciones

- Python: los archivos modificados se validaron con `ast.parse`.
- HTML: se insertaron IDs únicos para NO-01 a NO-07 sin cambiar etiquetas Django.
- **No se ejecutó `manage.py check`** en el entorno de generación porque el paquete Django no está instalado en este contenedor. Debes ejecutarlo en tu entorno local.

## Precauciones

El paquete parte de la versión `Gravior(3).zip`; compara los archivos si tienes cambios más recientes. No afecta la base de datos, pero sobrescribir `nosotros.html` o un Admin modificado más tarde sí puede perder cambios locales. No incluye ni reemplaza `.env`, `media/`, bases de datos, `static/` ni migraciones.
