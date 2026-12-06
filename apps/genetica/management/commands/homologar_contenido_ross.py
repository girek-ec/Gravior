"""Homologación selectiva GE-03 Ross. No importa bases ni copia archivos MEDIA."""
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from apps.genetica.models import GeneticLine, GeneticTechnicalSection, GeneticTechnicalItem

# Pestaña Cobb, pestaña Ross; orden, título Cobb, etiqueta, título Ross anterior,
# título Ross nuevo y texto editorial sin atribución a PDF no verificado.
PLAN = [('Cobb500',
  'Ross',
  [(1,
    'Objetivos de desempeño',
    'RENDIMIENTO',
    'Identificación genética',
    'Objetivos de desempeño',
    'Los objetivos de desempeño de Ross AP deben consultarse en las tablas oficiales de la variedad '
    'correspondiente e interpretarse como referencias técnicas según las condiciones locales.'),
   (2,
    'Crecimiento y conversión alimenticia',
    'EFICIENCIA',
    'Objetivos de producción',
    'Crecimiento y conversión alimenticia',
    'El desempeño productivo integra crecimiento, ganancia de peso, consumo y conversión alimenticia; estos '
    'indicadores deben analizarse junto con el manejo y la nutrición del lote.'),
   (3,
    'Uniformidad y robustez',
    'UNIFORMIDAD',
    'Lectura de resultados',
    'Uniformidad y robustez',
    'La uniformidad corporal y la robustez del lote Ross se evalúan mediante el seguimiento del peso, el '
    'desarrollo esquelético y las condiciones de manejo y nutrición.'),
   (4,
    'Viabilidad, bienestar y calidad',
    'BIENESTAR',
    'Fuentes técnicas vigentes',
    'Viabilidad, bienestar y calidad',
    'El seguimiento de la viabilidad, el bienestar animal, la condición física y la calidad del lote Ross '
    'complementa la evaluación de su desempeño productivo.')]),
 ('Incubación',
  'Incubación',
  [(1,
    'Calidad del pollito',
    'CALIDAD',
    'Planificación de incubación',
    'Calidad del pollito',
    'La calidad inicial del pollito condiciona su arranque. Se recomienda evaluar actividad, emplume, ombligo, '
    'patas y otros criterios de condición física del pollito Ross.'),
   (2,
    'Temperatura embrionaria',
    'TEMPERATURA',
    'Recepción y almacenamiento de huevos',
    'Temperatura embrionaria',
    'El control de la temperatura durante la incubación es determinante para la eclosión, la calidad del pollito '
    'y su desempeño posterior.'),
   (3,
    'Ventana de eclosión',
    'ECLOSIÓN',
    'Seguimiento de incubadoras',
    'Ventana de eclosión',
    'La ventana de eclosión permite evaluar el momento de nacimiento y su relación con hidratación, peso y '
    'condición del pollito al salir de la planta.'),
   (4,
    'Evaluación de la calidad',
    'EVALUACIÓN',
    'Evaluación del nacimiento',
    'Evaluación de la calidad',
    'La evaluación técnica considera reflejo, ombligo, patas, jarrete y defectos para clasificar la condición del '
    'pollito y orientar decisiones de manejo.')]),
 ('Recepción',
  'Recepción',
  [(1,
    'Preparación antes de la llegada',
    'PREPARACIÓN',
    'Preparación del alojamiento',
    'Preparación antes de la llegada',
    'Un buen recibo comienza antes de la llegada de las aves: limpieza, bioseguridad, cama, agua, equipos y '
    'condiciones ambientales deben estar preparados.'),
   (2,
    'Recibo y adaptación',
    'RECIBO',
    'Recepción de pollitos',
    'Recibo y adaptación',
    'Los primeros días son una etapa crítica. El objetivo es facilitar una transición rápida entre incubadora y '
    'granja, con acceso inmediato a agua, alimento y confort.'),
   (3,
    'Control de buche y acceso',
    'CONSUMO',
    'Acceso temprano al agua',
    'Control de buche y acceso',
    'La observación del llenado de buche ayuda a verificar que los pollitos hayan encontrado alimento y agua '
    'después del encasetamiento.'),
   (4,
    'Termorregulación inicial',
    'CONFORT',
    'Evaluación del arranque',
    'Termorregulación inicial',
    'Durante los primeros días las aves dependen del ambiente para mantener su temperatura, por lo que '
    'precalentamiento, piso, cama y comportamiento deben revisarse con atención.')]),
 ('Nutrición',
  'Nutrición',
  [(1,
    'Manejo del alimento',
    'ALIMENTO',
    'Fases de alimentación',
    'Manejo del alimento',
    'La disponibilidad temprana de alimento, su presentación y el espacio de comedero influyen en consumo, '
    'crecimiento y uniformidad del lote.'),
   (2,
    'Manejo del agua',
    'AGUA',
    'Conservación del alimento',
    'Manejo del agua',
    'El agua es un nutriente esencial y debe estar fresca, limpia y disponible desde el alojamiento, con presión '
    'y altura adecuadas en los sistemas de bebida.'),
   (3,
    'Sistemas de alimentación',
    'SISTEMAS',
    'Calidad y suministro de agua',
    'Sistemas de alimentación',
    'La configuración y operación de los sistemas de alimentación forman parte de la preparación del alojamiento '
    'y deben adaptarse a la edad y necesidades del lote Ross.'),
   (4,
    'Calidad y sanitización del agua',
    'CALIDAD',
    'Seguimiento de consumo',
    'Calidad y sanitización del agua',
    'La sanitización, limpieza del sistema y análisis del agua forman parte del programa de manejo para sostener '
    'un suministro adecuado y reducir riesgos.')]),
 ('Ambiente',
  'Ambiente',
  [(1,
    'Temperatura y confort',
    'TEMPERATURA',
    'Temperatura y humedad',
    'Temperatura y confort',
    'El manejo de temperatura debe acompañar la edad, densidad, humedad y comportamiento de las aves para '
    'mantener condiciones de confort.'),
   (2,
    'Calidad del aire',
    'AIRE',
    'Ventilación y aire',
    'Calidad del aire',
    'La calidad del aire depende de la ventilación, la humedad y el control de gases. Los parámetros de '
    'referencia deben consultarse en la guía vigente aplicable a Ross.'),
   (3,
    'Ventilación mínima',
    'MÍNIMA',
    'Programa de iluminación',
    'Ventilación mínima',
    'La ventilación mínima permite renovar aire y controlar humedad y gases sin generar corrientes perjudiciales '
    'para las aves jóvenes.'),
   (4,
    'Ventilación de transición y túnel',
    'TÚNEL',
    'Cama y espacio disponible',
    'Ventilación de transición y túnel',
    'La ventilación de transición, túnel, el enfriamiento evaporativo y la ventilación natural son estrategias '
    'que se ajustan a la edad de las aves y a las condiciones ambientales.')]),
 ('Bioseguridad',
  'Bioseguridad',
  [(1,
    'Bioseguridad de la granja',
    'BIOSEGURIDAD',
    'Control de ingreso',
    'Bioseguridad de la granja',
    'La bioseguridad reúne medidas orientadas a prevenir la introducción y propagación de agentes infecciosos '
    'dentro de la operación avícola.'),
   (2,
    'Sanitización de la granja',
    'SANITIZACIÓN',
    'Limpieza y desinfección',
    'Sanitización de la granja',
    'La limpieza y sanitización forman parte de la preparación entre lotes y deben integrarse con procedimientos '
    'consistentes de manejo.'),
   (3,
    'Vacunación',
    'VACUNACIÓN',
    'Peso y uniformidad',
    'Vacunación',
    'La vacunación debe integrarse con el programa de salud, bioseguridad y manejo de la granja, bajo la '
    'orientación del responsable veterinario.'),
   (4,
    'Registros y seguimiento',
    'REGISTROS',
    'Trazabilidad y mejora continua',
    'Registros y seguimiento',
    'El mantenimiento de registros permite documentar condiciones, consumos, resultados y eventos para facilitar '
    'seguimiento y toma de decisiones.')]),
 ('Documentos',
  'Documentos',
  [(1,
    'Rendimiento y nutrición Cobb500',
    'PDF 01',
    'Guía de manejo Ross',
    'Rendimiento y nutrición Ross',
    'Consultar los objetivos de desempeño y las recomendaciones nutricionales oficiales de la variedad Ross AP '
    'correspondiente. Documento oficial pendiente de vinculación.'),
   (2,
    'Desarrollo óptimo de pollos de engorde',
    'PDF 02',
    'Objetivos de rendimiento',
    'Desarrollo óptimo de pollos de engorde',
    'Consultar documentación técnica aplicable a incubación, transporte, crianza, ambiente, alimentación, agua y '
    'desarrollo temprano. Documento oficial pendiente de vinculación.'),
   (3,
    'Crianza de aves reproductoras',
    'PDF 03',
    'Documentación de incubación',
    'Crianza de aves reproductoras Ross',
    'Consultar la guía oficial aplicable a recepción, alimentación, agua, luz, temperatura, ventilación y '
    'desarrollo de aves reproductoras Ross. Documento oficial pendiente de vinculación.'),
   (4,
    'Manejo de pollos de engorde Cobb',
    'PDF 04',
    'Actualización y trazabilidad documental',
    'Manejo de pollos de engorde Ross',
    'Consultar el manual oficial de manejo de pollos de engorde Ross para bioseguridad, preparación, recibo, '
    'crecimiento, nutrición, agua, ventilación y registros. Documento oficial pendiente de vinculación.')])]

class Command(BaseCommand):
    help = 'Homologa las 28 fichas existentes de Ross usando las imágenes Cobb del entorno actual. Por defecto solo simula.'

    def add_arguments(self, parser):
        parser.add_argument('--apply', action='store_true', help='Confirma la escritura de las fichas Ross.')
        parser.add_argument('--reuse-document-images', action='store_true', help='Reutiliza también las cuatro imágenes de Documentos; verificar antes que no sean portadas o logos Cobb.')

    def handle(self, *args, **options):
        apply = options['apply']
        reuse_docs = options['reuse_document_images']
        with transaction.atomic():
            lines = GeneticLine.objects.all()
            if apply:
                lines = lines.select_for_update()
            try:
                cobb = lines.get(name__iexact='Cobb500')
                ross = lines.get(name__iexact='Ross')
            except (GeneticLine.DoesNotExist, GeneticLine.MultipleObjectsReturned) as exc:
                raise CommandError('Se necesita exactamente una línea Cobb500 y una Ross.') from exc
            sections = GeneticTechnicalSection.objects.all()
            items = GeneticTechnicalItem.objects.all()
            if apply:
                sections = sections.select_for_update()
                items = items.select_for_update()
            changes = []
            errors = []
            for cobb_title, ross_title, specs in PLAN:
                try:
                    cs = sections.get(genetic_line=cobb, title__iexact=cobb_title)
                    rs = sections.get(genetic_line=ross, title__iexact=ross_title)
                except (GeneticTechnicalSection.DoesNotExist, GeneticTechnicalSection.MultipleObjectsReturned):
                    errors.append(f'Pestaña ausente o duplicada: {cobb_title} / {ross_title}')
                    continue
                source = list(items.filter(section=cs).order_by('order', 'pk'))
                target = list(items.filter(section=rs).order_by('order', 'pk'))
                if len(source) != 4 or len(target) != 4:
                    errors.append(f'{ross_title}: se esperaban 4 fichas en cada línea; hay {len(source)} / {len(target)}.')
                    continue
                used = set()
                for order, source_title, label, old_title, new_title, desc in specs:
                    originals = [x for x in source if x.title == source_title and x.order == order and x.label == label]
                    candidates = [x for x in target if x.title in (old_title, new_title)]
                    if len(originals) != 1 or len(candidates) != 1 or candidates[0].pk in used:
                        errors.append(f'{ross_title}/{order}: correspondencia ambigua o modificada ({source_title} / {old_title} / {new_title}).')
                        continue
                    src, dst = originals[0], candidates[0]
                    used.add(dst.pk)
                    # No reemplazar enlaces existentes sin comprobar su pertenencia y correspondencia.
                    doc = dst.document if dst.document_id else None
                    if doc and (doc.genetic_line_id != ross.pk or dst.title != new_title or 'ejemplo' in doc.title.casefold()):
                        errors.append(f'{ross_title}/{order}: documento existente requiere revisión manual: {doc.title}.')
                        continue
                    is_doc = ross_title == 'Documentos'
                    values = dict(title=new_title, label=label, order=order,
                                  badge_text='PDF' if is_doc and doc and doc.is_active and doc.file else 'ROSS',
                                  source_name='Ross', source_role='Documento pendiente' if is_doc else 'Orientación técnica general',
                                  description=desc, is_active=src.is_active)
                    if doc:
                        # Un vínculo legítimo ya asignado no se toca, ni se altera su texto o fuente.
                        for key in ('badge_text', 'source_name', 'source_role', 'description'):
                            values.pop(key, None)
                    if not is_doc or reuse_docs:
                        if not src.image or not src.image.storage.exists(src.image.name):
                            errors.append(f'{ross_title}/{order}: imagen Cobb no disponible: {src.image.name or "sin imagen"}.')
                            continue
                        values['image'] = src.image.name
                    changed = {k: v for k, v in values.items() if (dst.image.name if k == 'image' else getattr(dst, k)) != v}
                    changes.append((dst, changed, ross_title, order))
            if errors:
                raise CommandError('Sin cambios. Revisar:\n' + '\n'.join(errors))
            if len(changes) != 28:
                raise CommandError(f'Se esperaban 28 correspondencias; se encontraron {len(changes)}. Sin cambios.')
            for dst, changed, section, order in changes:
                self.stdout.write(f'{section} {order:02d} | {changed.get("title", dst.title)} | {changed.get("image", dst.image.name) or "sin imagen"} | {"actualizar" if changed else "sin cambios"}')
            count = sum(bool(changed) for _, changed, _, _ in changes)
            if apply:
                # update evita volver a optimizar/copiar el archivo y no altera otros modelos.
                from django.utils import timezone
                for dst, changed, _, _ in changes:
                    if changed:
                        GeneticTechnicalItem.objects.filter(pk=dst.pk, section__genetic_line=ross).update(**changed, updated_at=timezone.now())
                self.stdout.write(self.style.SUCCESS(f'APLICADO: {count} fichas actualizadas de 28; {28-count} sin cambios.'))
            else:
                self.stdout.write(self.style.WARNING(f'SIMULACIÓN: {count} fichas por actualizar de 28. No se escribió nada.'))
            if not reuse_docs:
                self.stdout.write(self.style.WARNING('Imágenes de Documentos conservadas; use --reuse-document-images solo tras comprobar que las cuatro son genéricas.'))
            self.stdout.write('Cobb500, documentos, archivos MEDIA y demás registros no modificados.')
