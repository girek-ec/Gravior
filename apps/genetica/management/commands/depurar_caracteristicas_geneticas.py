"""Mantiene 3 características activas por línea, sin eliminar registros.

Uso:
  python manage.py depurar_caracteristicas_geneticas
  python manage.py depurar_caracteristicas_geneticas --apply
  python manage.py depurar_caracteristicas_geneticas --restore "backups/genetica/caracteristicas_....json"
"""
import json
import os
from datetime import datetime
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.genetica.models import GeneticFeature, GeneticLine

# Orden final de las tres características activas por línea.
# ID y título se comprueban antes de hacer cualquier cambio.
SELECCION = {
    'Cobb500': (
        (10, 'Eficiencia productiva'),
        (2, 'Uniformidad'),
        (13, 'Manejo técnico'),
    ),
    'Ross': (
        (7, 'Desempeño'),
        (17, 'Uniformidad y monitoreo'),
        (18, 'Bienestar y bioseguridad'),
    ),
}


def crear_respaldo(registros, operacion):
    carpeta = Path(settings.BASE_DIR) / 'backups' / 'genetica'
    carpeta.mkdir(parents=True, exist_ok=True)
    marca = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    ruta = carpeta / f'caracteristicas_{operacion}_{marca}.json'
    datos = {
        'formato': 'gravior-genetica-caracteristicas-v1',
        'operacion': operacion,
        'fecha': datetime.now().isoformat(timespec='seconds'),
        'registros': [
            {
                'id': obj.pk,
                'genetic_line_id': obj.genetic_line_id,
                'title': obj.title,
                'is_active': obj.is_active,
                'order': obj.order,
            }
            for obj in registros
        ],
    }
    temporal = ruta.with_suffix('.json.tmp')
    try:
        with temporal.open('w', encoding='utf-8') as salida:
            json.dump(datos, salida, ensure_ascii=False, indent=2)
        os.replace(temporal, ruta)
    finally:
        if temporal.exists():
            temporal.unlink()
    return ruta


class Command(BaseCommand):
    help = 'Deja 3 características activas por línea Cobb500/Ross, sin borrar datos; permite vista previa, respaldo y restauración.'

    def add_arguments(self, parser):
        opciones = parser.add_mutually_exclusive_group()
        opciones.add_argument('--apply', action='store_true', help='Realiza los cambios tras crear respaldo JSON.')
        opciones.add_argument('--restore', metavar='ARCHIVO_JSON', help='Restaura activo/orden desde un respaldo creado por este comando.')

    def handle(self, *args, **options):
        if options['restore']:
            return self.restaurar(options['restore'])
        return self.depurar(aplicar=options['apply'])

    def depurar(self, aplicar=False):
        with transaction.atomic():
            lineas = {}
            for nombre in SELECCION:
                candidatos = list(GeneticLine.objects.filter(name__iexact=nombre))
                if len(candidatos) != 1:
                    raise CommandError(
                        f'Esperaba una única línea «{nombre}»; encontré {len(candidatos)}. No se modificó nada.'
                    )
                lineas[nombre] = candidatos[0]

            consulta = GeneticFeature.objects.filter(genetic_line_id__in=[x.pk for x in lineas.values()])
            if aplicar:
                consulta = consulta.select_for_update()
            registros = list(consulta.order_by('genetic_line_id', 'pk'))
            por_id = {obj.pk: obj for obj in registros}

            # Comprobación de seguridad de los 6 ID, títulos y líneas proporcionados.
            for nombre, elegidos in SELECCION.items():
                for pk, titulo in elegidos:
                    obj = por_id.get(pk)
                    if obj is None or obj.genetic_line_id != lineas[nombre].pk or obj.title.strip() != titulo:
                        encontrado = f'{obj.title} / línea ID {obj.genetic_line_id}' if obj else 'ID inexistente'
                        raise CommandError(
                            f'No coincide {nombre}: ID {pk} debería ser «{titulo}»; encontré {encontrado}. '
                            'Revisa los registros antes de aplicar. No se modificó nada.'
                        )

            plan = []
            for nombre, linea in lineas.items():
                orden_elegidos = {pk: posicion for posicion, (pk, _) in enumerate(SELECCION[nombre], start=1)}
                items = [obj for obj in registros if obj.genetic_line_id == linea.pk]
                if len(items) < 3:
                    raise CommandError(f'{nombre} tiene menos de 3 registros; no se modificó nada.')
                self.stdout.write(f'\n{nombre} | {len(items)} características en base de datos:')
                for obj in items:
                    es_elegida = obj.pk in orden_elegidos
                    nuevo_activo = es_elegida
                    nuevo_orden = orden_elegidos[obj.pk] if es_elegida else obj.order
                    cambia = obj.is_active != nuevo_activo or obj.order != nuevo_orden
                    etiqueta = ('CONSERVAR ACTIVA' if es_elegida else 'DESACTIVAR')
                    if not cambia:
                        etiqueta += ' (sin cambio)'
                    self.stdout.write(
                        f'  ID {obj.pk:>3} | {obj.title} | {etiqueta}'
                        + (f' | orden final {nuevo_orden}' if es_elegida else '')
                    )
                    plan.append((obj, nuevo_activo, nuevo_orden, cambia))

            activos_finales = sum(1 for _, activo, _, _ in plan if activo)
            cambios = sum(1 for _, _, _, cambia in plan if cambia)
            self.stdout.write(f'\nResultado previsto: {activos_finales} activas (3 Cobb500 + 3 Ross).')
            self.stdout.write(f'Registros que cambiarían: {cambios}. No se eliminará ninguno.')
            if not aplicar:
                self.stdout.write(self.style.WARNING(
                    '\nVISTA PREVIA: no se modificó la base de datos. Para confirmar, ejecuta el comando con --apply.'
                ))
                return

            respaldo = crear_respaldo(registros, 'antes_de_aplicar')
            for obj, nuevo_activo, nuevo_orden, cambia in plan:
                if cambia:
                    obj.is_active = nuevo_activo
                    obj.order = nuevo_orden
                    obj.save(update_fields=['is_active', 'order'])
            self.stdout.write(self.style.SUCCESS(f'\nCAMBIOS APLICADOS. Copia de seguridad: {respaldo}'))
            self.stdout.write('Para deshacer: python manage.py depurar_caracteristicas_geneticas --restore "RUTA_DEL_JSON"')

    def restaurar(self, archivo):
        ruta = Path(archivo).expanduser()
        if not ruta.is_file():
            raise CommandError(f'No existe el respaldo: {ruta}')
        try:
            with ruta.open('r', encoding='utf-8') as entrada:
                datos = json.load(entrada)
        except (OSError, ValueError) as error:
            raise CommandError(f'No se pudo leer el JSON: {error}') from error
        if datos.get('formato') != 'gravior-genetica-caracteristicas-v1' or not isinstance(datos.get('registros'), list):
            raise CommandError('El archivo no corresponde a un respaldo de este comando.')
        originales = datos['registros']
        ids = [r['id'] for r in originales]
        if not originales or len(ids) != len(set(ids)):
            raise CommandError('El respaldo está vacío o tiene IDs duplicados.')
        with transaction.atomic():
            actuales = list(GeneticFeature.objects.select_for_update().filter(pk__in=ids).order_by('pk'))
            por_id = {obj.pk: obj for obj in actuales}
            for registro in originales:
                obj = por_id.get(registro['id'])
                if obj is None or obj.genetic_line_id != registro['genetic_line_id'] or obj.title != registro['title']:
                    raise CommandError(
                        f'ID {registro["id"]} ya no coincide con el respaldo. No se modificó nada.'
                    )
                if type(registro['is_active']) is not bool or type(registro['order']) is not int or registro['order'] < 0:
                    raise CommandError('El respaldo contiene un estado u orden inválido.')
            respaldo_actual = crear_respaldo(actuales, 'antes_de_restaurar')
            for registro in originales:
                obj = por_id[registro['id']]
                if obj.is_active != registro['is_active'] or obj.order != registro['order']:
                    obj.is_active = registro['is_active']
                    obj.order = registro['order']
                    obj.save(update_fields=['is_active', 'order'])
            self.stdout.write(self.style.SUCCESS(f'Restaurados {len(originales)} registros desde: {ruta}'))
            self.stdout.write(f'Respaldo del estado previo a restaurar: {respaldo_actual}')
