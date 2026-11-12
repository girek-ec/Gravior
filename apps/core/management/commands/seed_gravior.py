"""Carga todo el contenido de ejemplo de GRAVIOR con un solo comando.

Uso:
    python manage.py seed_gravior
    python manage.py seed_gravior --fill-blanks

Este comando orquesta los bloques existentes A-E. No inventa ni carga
indicadores comerciales (Statistic) y no crea mensajes de contacto.
"""

from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.db import transaction


SEED_COMMANDS = (
    ('seed_bloque_a', 'Bloque A · Configuración e Inicio'),
    ('seed_bloque_b', 'Bloque B · Empresa, Genética, Calidad y bioseguridad'),
    ('seed_bloque_c', 'Bloque C · Productos e Infraestructura'),
    ('seed_bloque_d', 'Bloque D · Equipo y Aliados'),
    ('seed_bloque_e', 'Bloque E · Actualidad y Contacto'),
)


class Command(BaseCommand):
    help = 'Carga todo el contenido base de GRAVIOR ejecutando los bloques A-E en orden.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--fill-blanks',
            action='store_true',
            help='Completa únicamente campos vacíos sin sobrescribir contenido existente.',
        )

    def handle(self, *args, **options):
        fill_blanks = options['fill_blanks']

        self.stdout.write('')
        self.stdout.write(self.style.MIGRATE_HEADING('=' * 68))
        self.stdout.write(self.style.MIGRATE_HEADING(' GRAVIOR · CARGA GENERAL DE CONTENIDO'))
        self.stdout.write(self.style.MIGRATE_HEADING('=' * 68))

        with transaction.atomic():
            for command_name, label in SEED_COMMANDS:
                self.stdout.write('')
                self.stdout.write(self.style.HTTP_INFO(f'▶ {label}'))
                call_command(
                    command_name,
                    fill_blanks=fill_blanks,
                    stdout=self.stdout,
                    stderr=self.stderr,
                )

        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS('=' * 68))
        self.stdout.write(self.style.SUCCESS(' GRAVIOR · CARGA COMPLETADA CORRECTAMENTE'))
        self.stdout.write(self.style.SUCCESS('=' * 68))
        self.stdout.write('')
        self.stdout.write('No se cargaron cifras de indicadores: requieren datos oficiales aprobados.')
        self.stdout.write('No se crearon mensajes de contacto: deben provenir del formulario web.')
