"""Precarga editorial de Ross con las mismas siete pestañas de COBB500.

Uso:
  python manage.py poblar_ross --dry-run
  python manage.py poblar_ross
  python manage.py poblar_ross --slug ross-308  # si ya existe con ese slug
  python manage.py poblar_ross --overwrite     # reemplaza textos existentes de Ross (opcional)

El contenido es orientativo, NO reproduce tablas oficiales de rendimiento.
"""
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.db.models import Max
from django.utils.text import slugify

from apps.genetica.models import (
    GeneticFeature,
    GeneticLine,
    GeneticTechnicalItem,
    GeneticTechnicalSection,
)


LINE_DATA = {
    "brand_name": "Ross",
    "summary": (
        "Orientaciones de manejo y seguimiento productivo para granjas que "
        "trabajan con genética Ross."
    ),
    "description": (
        "La genética Ross se acompaña de recomendaciones de manejo para las "
        "distintas etapas de producción. Esta sección reúne información "
        "orientativa sobre recepción, crianza, ambiente, alimentación, "
        "bienestar y seguimiento del lote. Los parámetros y objetivos "
        "específicos deben comprobarse en la guía vigente de la variedad "
        "Ross utilizada y ajustarse a las condiciones de cada granja."
    ),
    "application": (
        "Acompañamiento técnico para el manejo y monitoreo de lotes "
        "según las condiciones de producción."
    ),
}

# Título, descripción. Tarjetas GE-05: visibles solo si Ross es la línea destacada.
FEATURES = [
    (
        "Manejo orientado al potencial productivo",
        "Un ambiente adecuado, un consumo controlado y registros confiables "
        "permiten evaluar el desempeño del lote frente a objetivos vigentes.",
    ),
    (
        "Uniformidad y monitoreo",
        "El seguimiento periódico del peso y la uniformidad ayuda a detectar "
        "variaciones y a definir ajustes oportunos de manejo.",
    ),
    (
        "Bienestar y bioseguridad",
        "La higiene, el control de accesos y las condiciones ambientales "
        "forman parte del cuidado diario de las aves.",
    ),
    (
        "Acompañamiento técnico",
        "La interpretación de los datos del lote debe apoyarse en personal "
        "técnico y en la documentación vigente para la variedad Ross utilizada.",
    ),
]

# Cada pestaña contiene: (nombre, [(etiqueta, título, descripción), ...]).
# Son textos generales para revisión editorial y técnica antes de publicar.
TECHNICAL_SECTIONS = [('Ross',
  [('Identificación',
    'Identificación genética',
    'Registrar la denominación comercial exacta de la variedad Ross empleada en la granja. Verificar '
    'que las guías de manejo y de objetivos productivos correspondan a esa variedad y a su versión '
    'vigente.'),
   ('Planificación',
    'Objetivos de producción',
    'Definir indicadores de seguimiento de acuerdo con el propósito productivo, el sistema de '
    'crianza y las recomendaciones técnicas aplicables. No utilizar metas de otra línea genética '
    'como referencia.'),
   ('Indicadores',
    'Lectura de resultados',
    'Analizar conjuntamente peso, uniformidad, consumo, conversión alimenticia y mortalidad. '
    'Interpretar cambios con el historial sanitario y ambiental de cada lote.'),
   ('Documentos',
    'Fuentes técnicas vigentes',
    'Consultar los manuales oficiales de manejo y los objetivos productivos de la variedad Ross '
    'seleccionada. Revisar su fecha y región de aplicación antes de incorporarlos al programa de '
    'trabajo.')]),
 ('Incubación',
  [('Planificación',
    'Planificación de incubación',
    'Verificar que los huevos para incubar provengan del programa reproductivo y del proveedor '
    'correspondiente. Seguir los procedimientos aprobados para la variedad Ross utilizada y '
    'registrar la información de origen del lote.'),
   ('Trazabilidad',
    'Recepción y almacenamiento de huevos',
    'Comprobar identificación, limpieza e integridad de los huevos. Controlar y registrar las '
    'condiciones de almacenamiento y manejo según el protocolo de incubación vigente.'),
   ('Proceso',
    'Seguimiento de incubadoras',
    'Supervisar los equipos y los registros de temperatura, humedad, ventilación y volteo conforme '
    'al programa técnico autorizado. Documentar desviaciones y acciones correctivas.'),
   ('Nacimiento',
    'Evaluación del nacimiento',
    'Registrar resultados de nacimiento y calidad inicial de los pollitos mediante criterios '
    'previamente definidos. Relacionar las observaciones con la trazabilidad y las condiciones del '
    'proceso.')]),
 ('Recepción',
  [('Preparación',
    'Preparación del alojamiento',
    'Antes de recibir el lote, revisar limpieza, cama, bebederos, comederos, ventilación y equipos '
    'de calefacción. Confirmar que el ambiente esté estable y que los suministros estén '
    'disponibles.'),
   ('Recepción',
    'Recepción de pollitos',
    'Organizar una descarga cuidadosa, verificar el estado general de los pollitos y distribuirlos '
    'sin demoras en un área preparada. Registrar fecha, procedencia y observaciones iniciales.'),
   ('Agua',
    'Acceso temprano al agua',
    'Mantener agua limpia y accesible desde el inicio. Comprobar altura, funcionamiento y '
    'distribución de los bebederos y verificar que las aves los utilicen correctamente.'),
   ('Observación',
    'Evaluación del arranque',
    'Observar actividad, distribución de las aves, consumo y condiciones de la cama durante los '
    'primeros días. Registrar hallazgos para corregir oportunamente las condiciones de crianza.')]),
 ('Nutrición',
  [('Alimento',
    'Fases de alimentación',
    'Coordinar el plan alimenticio con un profesional de nutrición avícola y adaptar las fases a la '
    'variedad, edad y objetivos del lote, utilizando recomendaciones técnicas vigentes.'),
   ('Calidad',
    'Conservación del alimento',
    'Verificar condiciones de almacenamiento, rotación y limpieza de silos y comederos. Evitar '
    'humedad y contaminación que puedan afectar la calidad del alimento suministrado.'),
   ('Hidratación',
    'Calidad y suministro de agua',
    'Controlar disponibilidad, limpieza y funcionamiento de la red de agua. Registrar consumos y '
    'atender cambios anormales en coordinación con el responsable técnico.'),
   ('Consumo',
    'Seguimiento de consumo',
    'Registrar alimento y agua consumidos de manera periódica. Comparar tendencias con el '
    'comportamiento y los demás indicadores del lote, sin sacar conclusiones de un dato aislado.')]),
 ('Ambiente',
  [('Ambiente',
    'Temperatura y humedad',
    'Vigilar las condiciones ambientales y el comportamiento de las aves para identificar '
    'incomodidad térmica. Ajustar la operación conforme a la etapa de crecimiento y a la guía '
    'vigente.'),
   ('Ventilación',
    'Ventilación y aire',
    'Mantener una renovación de aire suficiente y evitar corrientes perjudiciales sobre las aves. '
    'Prestar atención a humedad, polvo y acumulación de gases dentro del alojamiento.'),
   ('Luz',
    'Programa de iluminación',
    'Aplicar un programa de luz y oscuridad acorde con la etapa productiva, el bienestar y las '
    'recomendaciones de la variedad. Revisar distribución y funcionamiento de las luminarias.'),
   ('Cama',
    'Cama y espacio disponible',
    'Revisar humedad, compactación y limpieza de la cama. Comprobar que el espacio y el acceso a '
    'equipos permitan una distribución adecuada de las aves.')]),
 ('Bioseguridad',
  [('Accesos',
    'Control de ingreso',
    'Definir medidas de acceso para visitantes, personal, equipos y vehículos. Mantener registros y '
    'seguir el protocolo de bioseguridad establecido para las instalaciones.'),
   ('Higiene',
    'Limpieza y desinfección',
    'Aplicar procedimientos documentados de limpieza y desinfección entre lotes y durante la '
    'operación cuando corresponda. Verificar su ejecución con el responsable de bioseguridad.'),
   ('Pesajes',
    'Peso y uniformidad',
    'Realizar muestreos representativos con un procedimiento consistente. Registrar pesos y '
    'dispersión para comparar resultados con los objetivos vigentes de la variedad utilizada.'),
   ('Registros',
    'Trazabilidad y mejora continua',
    'Conservar datos de ingreso, mortalidad, consumo, ambiente y crecimiento. Revisar tendencias con '
    'el equipo técnico y documentar las acciones correctivas aplicadas.')]),
 ('Documentos',
  [('Manuales',
    'Guía de manejo Ross',
    'Incorporar el manual oficial vigente correspondiente a la variedad Ross comercializada. '
    'Registrar su edición y verificar su alcance antes de utilizar sus recomendaciones en la '
    'granja.'),
   ('Rendimiento',
    'Objetivos de rendimiento',
    'Consultar y cargar únicamente las tablas oficiales de objetivos productivos que correspondan a '
    'la variedad Ross y al sistema de crianza. Evitar mezclar parámetros de otras líneas.'),
   ('Incubación',
    'Documentación de incubación',
    'Incluir guías de incubación autorizadas que correspondan al origen de los huevos y al proceso '
    'utilizado. Verificar fecha, versión y condiciones de aplicación.'),
   ('Control',
    'Actualización y trazabilidad documental',
    'Revisar periódicamente que los documentos técnicos estén actualizados y aprobados para su '
    'distribución. Mantener una referencia de edición y retirar los archivos obsoletos.')])]

# Renombra solo títulos que creó la versión anterior del comando.
# Conserva PK, slug y contenidos ya editados en Django Admin.
LEGACY_SECTION_NAMES = {
    "Ross": "Perfil de la línea",
    "Recepción": "Recepción y crianza",
    "Nutrición": "Nutrición y agua",
    "Ambiente": "Ambiente y bienestar",
    "Bioseguridad": "Control y bioseguridad",
}


class Command(BaseCommand):
    help = (
        "Crea siete pestañas Ross (igual que COBB500), sin duplicar registros "
        "ni sobrescribir ediciones existentes."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--dry-run", action="store_true",
            help="Simula el comando y revierte todos los cambios."
        )
        parser.add_argument(
            "--slug", type=str, default=None,
            help="Slug de una línea Ross existente, por ejemplo ross-308."
        )
        parser.add_argument(
            "--overwrite", action="store_true",
            help="Actualiza textos sembrados. No altera imágenes, documentos, enlaces ni estado activo."
        )

    def _set_text_fields(self, instance, values, overwrite=False, placeholders=None):
        placeholders = placeholders or {}
        changed = []
        for field, value in values.items():
            current = getattr(instance, field)
            # Además de campos vacíos, corrige defaults de COBB en fichas Ross.
            can_fill = current is None or current == "" or current in placeholders.get(field, ())
            if (overwrite or can_fill) and current != value:
                setattr(instance, field, value)
                changed.append(field)
        if changed:
            instance.save()
        return bool(changed)

    def _get_line(self, requested_slug):
        if requested_slug:
            line = GeneticLine.objects.filter(slug=requested_slug).first()
            if not line:
                raise CommandError(
                    f"No existe la línea con slug '{requested_slug}'. "
                    "Comprueba el identificador en el administrador."
                )
            if not line.name.strip().casefold().startswith("ross"):
                raise CommandError(
                    f"La línea '{line.name}' no corresponde a Ross. "
                    "No se modificó ninguna otra línea genética."
                )
            return line, False

        direct = GeneticLine.objects.filter(name__iexact="Ross").order_by("pk").first()
        if direct:
            return direct, False
        direct_slug = GeneticLine.objects.filter(slug="ross").first()
        if direct_slug and direct_slug.name.strip().casefold().startswith("ross"):
            return direct_slug, False
        ross_lines = [
            line for line in GeneticLine.objects.filter(name__istartswith="Ross").order_by("pk")
            if line.name.strip().casefold().startswith("ross")
        ]
        if len(ross_lines) == 1:
            return ross_lines[0], False
        if len(ross_lines) > 1:
            names = ", ".join(f"{line.name} ({line.slug})" for line in ross_lines)
            raise CommandError(
                "Hay varias líneas Ross: " + names + ". Indica --slug <identificador>."
            )
        order_max = GeneticLine.objects.aggregate(max_order=Max("order"))["max_order"] or 0
        line = GeneticLine.objects.create(
            name="Ross", slug="ross", order=order_max + 10,
            is_active=True, is_featured=False, **LINE_DATA,
        )
        return line, True

    def _get_section(self, line, title, order):
        # Prioriza una pestaña que ya lleva el título correcto.
        section = GeneticTechnicalSection.objects.filter(
            genetic_line=line, title__iexact=title
        ).order_by("pk").first()
        if section is None:
            # Compatibilidad con el comando anterior (cinco pestañas).
            previous_title = LEGACY_SECTION_NAMES.get(title)
            if previous_title:
                section = GeneticTechnicalSection.objects.filter(
                    genetic_line=line, title__iexact=previous_title
                ).order_by("pk").first()
                if section is not None:
                    section.title = title
                    section.order = order
                    section.save(update_fields=["title", "order", "updated_at"])
                    return section, False
        if section is not None:
            if section.order != order:
                section.order = order
                section.save(update_fields=["order", "updated_at"])
            return section, False
        candidate = f"{line.slug[:35]}-{slugify(title)}"[:70]
        collision = GeneticTechnicalSection.objects.filter(slug=candidate).first()
        if collision:
            # No vincular o modificar pestañas ajenas a Ross.
            raise CommandError(
                f"El identificador de pestaña '{candidate}' ya está ocupado. "
                "Revisa las pestañas existentes en Django Admin."
            )
        return GeneticTechnicalSection.objects.create(
            genetic_line=line, title=title, slug=candidate,
            order=order, is_active=True,
        ), True

    def handle(self, *args, **options):
        dry_run = options["dry_run"]
        overwrite = options["overwrite"]
        counts = {"line": 0, "features": 0, "sections": 0, "items": 0, "completed": 0}
        with transaction.atomic():
            line, created = self._get_line(options["slug"])
            counts["line"] = int(created)
            if not created and self._set_text_fields(line, LINE_DATA, overwrite):
                counts["completed"] += 1

            for position, (title, description) in enumerate(FEATURES, start=1):
                feature = GeneticFeature.objects.filter(
                    genetic_line=line, title__iexact=title
                ).first()
                if feature is None:
                    GeneticFeature.objects.create(
                        genetic_line=line, title=title, description=description,
                        icon_class="bi bi-check-circle", link_url="#genetica-tecnica",
                        order=position * 10, is_active=True,
                    )
                    counts["features"] += 1
                elif self._set_text_fields(feature, {"description": description}, overwrite):
                    counts["completed"] += 1

            for position, (title, items) in enumerate(TECHNICAL_SECTIONS, start=1):
                section, created = self._get_section(line, title, position * 10)
                counts["sections"] += int(created)
                for item_position, (label, item_title, description) in enumerate(items, start=1):
                    values = {
                        "label": label,
                        "badge_text": "ROSS",
                        "source_name": "GRAVIOR",
                        "source_role": "Orientación técnica general",
                        "description": description,
                    }
                    item = GeneticTechnicalItem.objects.filter(
                        section=section, title__iexact=item_title
                    ).first()
                    if item is None:
                        GeneticTechnicalItem.objects.create(
                            section=section, title=item_title, order=item_position * 10,
                            is_active=True, **values,
                        )
                        counts["items"] += 1
                    elif self._set_text_fields(
                        item, values, overwrite,
                        placeholders={"badge_text": ("COBB",), "source_name": ("Cobb",)},
                    ):
                        counts["completed"] += 1

            if dry_run:
                transaction.set_rollback(True)

        status = "SIMULACIÓN (sin guardar)" if dry_run else "REGISTROS GUARDADOS"
        self.stdout.write(self.style.SUCCESS(f"{status} · Línea: {line.name} [{line.slug}]"))
        self.stdout.write(
            f"Creados: {counts['line']} línea(s), {counts['features']} característica(s), "
            f"{counts['sections']} pestaña(s), {counts['items']} ficha(s). "
            f"Campos completados: {counts['completed']}."
        )
        other_titles = list(
            GeneticTechnicalSection.objects.filter(genetic_line=line, is_active=True)
            .exclude(title__in=[title for title, _ in TECHNICAL_SECTIONS])
            .values_list("title", flat=True)
        )
        if other_titles:
            self.stdout.write(self.style.WARNING(
                "Otras pestañas activas de Ross (no se eliminaron): "
                + ", ".join(other_titles)
                + ". Revisa su publicación en el administrador."
            ))
        if not line.is_active:
            self.stdout.write(self.style.WARNING(
                "La línea Ross está inactiva; actívala desde el administrador para que aparezca."
            ))
        self.stdout.write(
            "No se crean PDF; no se cambian imágenes, enlaces ni los estados de publicación. "
            "Revisar y validar textos con la guía oficial de la variedad Ross utilizada."
        )
