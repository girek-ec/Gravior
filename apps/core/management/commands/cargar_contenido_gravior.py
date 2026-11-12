"""Carga editorial NO destructiva para GRAVIOR.

Se instala en apps/core/management/commands/; requiere las apps del proyecto.
Por defecto solo muestra un plan: python manage.py cargar_contenido_gravior
Para escribir en BD:          python manage.py cargar_contenido_gravior --apply
Assets locales autorizados:   python manage.py cargar_contenido_gravior --apply --assets-dir gravior_seed_assets
Datos reales adicionales:     python manage.py cargar_contenido_gravior --apply --datos datos_confirmados_gravior.json

Este comando nunca borra registros ni sobreescribe campos ya rellenados.
Los textos son propuestas editoriales para revisión antes de publicar.
"""

import json
import re
from contextlib import ExitStack
from datetime import date
from pathlib import Path

from django.apps import apps
from django.core.exceptions import ObjectDoesNotExist, ValidationError
from django.core.files import File
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone
from django.utils.text import slugify


FOUNDATION = date(2015, 9, 22)
ADMIN_ADDRESS = 'Av. La Independencia S/N, sector Quito Barnuevo'
PRODUCTION_ADDRESS = 'Sitio Panupalí 1 S/N, km 20 vía Piñas'
INSTAGRAM = 'https://www.instagram.com/gravior.ec/'
COMPANY = 'GRAVIOR'
LEGAL = 'Granja Avícola Orquídeas & Asociados Gravior S.A.'
CITY = 'Piñas'
PROVINCE = 'El Oro'
COUNTRY = 'Ecuador'

# Todas las clases entregadas por el usuario; las clases abstractas no se cargan.
MODEL_NAMES = (
    'SiteConfiguration', 'CorporateEmail', 'SocialNetwork', 'CallToAction',
    'AboutPage', 'CorporateValue', 'HeroSlide', 'Differential', 'Statistic', 'ProcessStep',
    'GeneticsPage', 'GeneticLine', 'GeneticFeature', 'GeneticDocument',
    'GeneticTechnicalSection', 'GeneticTechnicalItem',
    'QualityPage', 'QualityArea', 'QualityStep',
    'ProductCategory', 'Product', 'ProductFeature', 'ProductDocument',
    'FacilityCategory', 'Facility', 'FacilityGallery',
    'TeamMember', 'Partner', 'PostCategory', 'Post',
    'ContactReason', 'ContactMessage',
)


def _normal(text):
    return re.sub(r'[^a-z0-9]+', '', slugify(str(text or '')))


def _blank(value):
    if value is None:
        return True
    if isinstance(value, str):
        return not value.strip()
    # Django FieldFile sin archivo es falsy.
    if hasattr(value, '_committed') and hasattr(value, 'name'):
        return not bool(value.name)
    return False  # Nunca reinterpretar False o 0 como vacío.


def _safe_get_field(obj, name):
    """Lee un campo con seguridad cuando una FK todavía no tiene relación.

    Django lanza RelatedObjectDoesNotExist al leer ``obj.categoria``
    de un modelo recién creado sin FK asignada. En una simulación,
    algunas relaciones aún no tienen PK; solo debemos tratarlas
    como vacías, sin guardar registros por adelantado.
    """
    try:
        return getattr(obj, name)
    except ObjectDoesNotExist:
        return None


class Command(BaseCommand):
    help = 'Completa contenido editorial GRAVIOR sin borrar ni sobreescribir datos; simula salvo --apply.'

    def add_arguments(self, parser):
        parser.add_argument('--apply', action='store_true', help='Guardar cambios; sin este flag solo simula.')
        parser.add_argument('--assets-dir', default='gravior_seed_assets', help='Carpeta con fotos/logos/PDF reales autorizados.')
        parser.add_argument('--datos', default='datos_confirmados_gravior.json', help='JSON opcional con equipo, productos, aliados, instalaciones, noticias y correos confirmados.')
        parser.add_argument('--whatsapp', default='', help='Número oficial de WhatsApp, solo si GRAVIOR lo confirmó (con +593).')
        parser.add_argument('--report', default='', help='Ruta opcional para guardar reporte textual.')

    def handle(self, *args, **options):
        self.apply = options['apply']
        self.assets_dir = Path(options['assets_dir']).expanduser().resolve()
        self.report = []
        self.counters = dict(creados=0, completados=0, sin_cambios=0, omitidos=0, errores=0)
        self.files = ExitStack()
        self.models = {}
        for name in MODEL_NAMES:
            matches = [m for m in apps.get_models() if m.__name__ == name and m.__module__.startswith('apps.')]
            if len(matches) == 1:
                self.models[name] = matches[0]
            elif len(matches) > 1:
                raise CommandError(f'Modelo ambiguo {name}: {[m._meta.label for m in matches]}')
            else:
                self._log('AVISO', f'Modelo no instalado: {name}. Se omitirá.')

        # Archivo JSON opcional, solo formato conocido, sin credenciales.
        self.extra = {}
        data_path = Path(options['datos']).expanduser()
        if data_path.is_file():
            try:
                self.extra = json.loads(data_path.read_text(encoding='utf-8'))
                if not isinstance(self.extra, dict):
                    raise ValueError('la raíz debe ser un objeto JSON')
            except (OSError, ValueError) as exc:
                raise CommandError(f'No se pudo leer --datos: {exc}') from exc

        self.whatsapp = options['whatsapp'].strip()
        if self.whatsapp and not re.fullmatch(r'\+?[0-9\s()\-]{9,25}', self.whatsapp):
            raise CommandError('--whatsapp debe ser un número válido, preferiblemente +593...')
        self._log('MODO', 'APLICAR cambios en BD' if self.apply else 'SIMULACIÓN, sin modificar BD ni archivos')
        self._log('NOTA', 'Contenido editorial propuesto, revisar y aprobar antes de publicar.')
        try:
            with self.files:
                if self.apply:
                    with transaction.atomic():
                        self._seed()
                else:
                    self._seed()
        except (ValidationError, OSError, ValueError) as exc:
            raise CommandError(f'Operación cancelada; la transacción de BD se revierte: {exc}') from exc
        finally:
            if options['report']:
                out = Path(options['report']).expanduser()
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_text('\n'.join(self.report) + '\n', encoding='utf-8')

        self.stdout.write('\nResumen: ' + ' · '.join(f'{k}: {v}' for k, v in self.counters.items()))
        self.stdout.write('Los modelos ContactMessage, documentos sin PDF y datos personales no se rellenan con ejemplos falsos.')
        if not self.apply:
            self.stdout.write(self.style.WARNING('Esta ejecución fue una simulación. Para guardar: --apply (después de respaldar la BD).'))

    def _log(self, kind, msg):
        line = f'[{kind}] {msg}'
        self.report.append(line)
        self.stdout.write(line)

    def _model(self, name):
        return self.models.get(name)

    def _asset(self, relative, kind='image'):
        if not relative:
            return None
        relative = str(relative).replace('\\', '/')
        if relative.startswith('/') or '..' in Path(relative).parts:
            raise CommandError(f'Ruta de archivo insegura: {relative}')
        path = (self.assets_dir / relative).resolve()
        if not path.is_relative_to(self.assets_dir):
            raise CommandError(f'Archivo fuera de la carpeta autorizada: {relative}')
        if not path.is_file():
            return None
        suffix = path.suffix.lower()
        if kind == 'image':
            if suffix not in {'.png', '.jpg', '.jpeg', '.webp'}:
                raise CommandError(f'Imagen no admitida: {relative}')
            try:
                from PIL import Image
                with Image.open(path) as img:
                    img.verify()
            except (ImportError, OSError, ValueError) as exc:
                raise CommandError(f'Imagen inválida: {relative} ({exc})') from exc
        elif kind == 'pdf':
            if suffix != '.pdf':
                raise CommandError(f'PDF inválido: {relative}')
            with path.open('rb') as fh:
                if fh.read(5) != b'%PDF-':
                    raise CommandError(f'PDF inválido: {relative}')
        return path

    def _file_value(self, relative, kind='image'):
        p = self._asset(relative, kind)
        if p is None:
            return None
        if not self.apply:
            return str(p)  # Solo para el plan; nunca escribir archivos.
        handle = self.files.enter_context(p.open('rb'))
        return File(handle, name=p.name)

    def _find(self, model, key, value, aliases=()):
        if model is None:
            return None
        obj = model.objects.filter(**{f'{key}__iexact': value}).first()
        if obj:
            return obj
        for alias in aliases:
            obj = model.objects.filter(**{f'{key}__iexact': alias}).first()
            if obj:
                return obj
        # Registros conocidos como Cobb 500 / Cobb500: no duplicarlos.
        norms = {_normal(value), *(_normal(alias) for alias in aliases)}
        for existing in model.objects.only(model._meta.pk.name, key):
            if _normal(getattr(existing, key)) in norms:
                return existing
        return None

    def _put(self, name, key, value, data, *, files=None, aliases=(), singleton=False, instance=None):
        """Crear si procede o llenar solo campos vacíos; jamás sobreescribe los existentes."""
        model = self._model(name)
        if model is None:
            return None
        files = files or {}
        if instance is not None:
            obj = instance
        elif singleton:
            existing = list(model.objects.order_by('pk')[:2])
            if len(existing) > 1:
                self._log('OMITIR', f'{name}: hay varios registros aunque debería ser singleton.')
                self.counters['omitidos'] += 1
                return None
            obj = existing[0] if existing else None
        else:
            obj = self._find(model, key, value, aliases)
        created = obj is None
        if created:
            obj = model()
        # Registros existentes: únicamente campos vacíos. Reglas de seguridad de archivos.
        fields_by_name = {f.name: f for f in model._meta.concrete_fields}
        changed = []
        initial = {**data}
        if not singleton:
            initial[key] = value
        for field, val in initial.items():
            if field not in fields_by_name:
                self._log('AVISO', f'{name}: campo {field} ausente en versión instalada. Se omite.')
                continue
            if field in {'id', 'created_at', 'updated_at'}:
                continue
            old = _safe_get_field(obj, field)
            if not created and not _blank(old):
                continue
            if _blank(val):
                continue
            setattr(obj, field, val)
            changed.append(field)
        for field, spec in files.items():
            if field not in fields_by_name:
                continue
            if not created and not _blank(_safe_get_field(obj, field)):
                continue
            rel, kind = (spec if isinstance(spec, tuple) else (spec, 'image'))
            file_path = self._asset(rel, kind)
            if file_path:
                setattr(obj, field, self._file_value(rel, kind))
                changed.append(field)
        if created:
            # No se crean registros sin archivos obligatorios; evitan enlaces .url rotos.
            from django.db.models import FileField
            missing = [f.name for f in model._meta.concrete_fields if isinstance(f, FileField)
                       and not f.blank and not _safe_get_field(obj, f.name)]
            missing += [f.name for f in model._meta.concrete_fields if
                        not f.blank and not f.primary_key and not f.auto_created and
                        not getattr(f, 'auto_now', False) and not getattr(f, 'auto_now_add', False) and
                        not isinstance(f, FileField) and _blank(_safe_get_field(obj, f.name))]
            if missing:
                self._log('PENDIENTE', f'{name} ({value}): faltan campos obligatorios: {", ".join(dict.fromkeys(missing))}')
                self.counters['omitidos'] += 1
                return None
            if self.apply:
                obj.full_clean()
                obj.save()
            self._log('CREAR' if self.apply else 'CREARÍA', f'{name}: {value}')
            self.counters['creados'] += 1
        elif changed:
            if self.apply:
                # No validamos campos antiguos ajenos a esta modificación.
                exclude = [f.name for f in model._meta.concrete_fields if f.name not in changed]
                obj.full_clean(exclude=exclude, validate_unique=False, validate_constraints=False)
                obj.save(update_fields=list(set(changed + (['updated_at'] if 'updated_at' in fields_by_name else []))))
            self._log('COMPLETAR' if self.apply else 'COMPLETARÍA', f'{name}: {value} -> {", ".join(changed)}')
            self.counters['completados'] += 1
        else:
            self.counters['sin_cambios'] += 1
        return obj

    def _child(self, name, foreign_field, parent, key, value, data, *, files=None):
        if parent is None:
            return None
        files = files or {}
        if not self.apply and parent.pk is None:
            # Parent existiría al aplicar. No consultar un FK todavía no guardado.
            model = self._model(name)
            if model is None:
                return None
            from django.db.models import FileField
            obj = model(**{foreign_field: parent, key: value, **data})
            for field, spec in files.items():
                if field not in {f.name for f in model._meta.concrete_fields}:
                    continue
                rel, kind = (spec if isinstance(spec, tuple) else (spec, 'image'))
                if self._asset(rel, kind):
                    setattr(obj, field, self._file_value(rel, kind))
            missing = [f.name for f in model._meta.concrete_fields if
                       not f.blank and not f.primary_key and not f.auto_created and
                       not getattr(f, 'auto_now', False) and not getattr(f, 'auto_now_add', False) and
                       (_blank(_safe_get_field(obj, f.name)) if not isinstance(f, FileField)
                        else not _safe_get_field(obj, f.name))]
            if missing:
                self._log('PENDIENTE', f'{name} ({value}): faltan {", ".join(missing)}')
                self.counters['omitidos'] += 1
                return None
            self._log('CREARÍA', f'{name}: {value} (dependiente nuevo)')
            self.counters['creados'] += 1
            return obj
        model = self._model(name)
        if model is None:
            return None
        obj = model.objects.filter(**{foreign_field: parent, f'{key}__iexact': value}).first()
        # No usar _put porque el título de un hijo puede repetirse en padres diferentes.
        if obj:
            fields_by_name = {f.name: f for f in model._meta.concrete_fields}
            changed = []
            for k, v in data.items():
                if k in fields_by_name and _blank(_safe_get_field(obj, k)) and not _blank(v):
                    setattr(obj, k, v)
                    changed.append(k)
            for field, spec in files.items():
                if field not in fields_by_name or not _blank(_safe_get_field(obj, field)):
                    continue
                rel, kind = (spec if isinstance(spec, tuple) else (spec, 'image'))
                if self._asset(rel, kind):
                    setattr(obj, field, self._file_value(rel, kind))
                    changed.append(field)
            if changed:
                if self.apply:
                    exclude = [f.name for f in model._meta.concrete_fields if f.name not in changed]
                    obj.full_clean(exclude=exclude, validate_unique=False, validate_constraints=False)
                    obj.save(update_fields=changed + (['updated_at'] if 'updated_at' in fields_by_name else []))
                self._log('COMPLETAR' if self.apply else 'COMPLETARÍA', f'{name}: {value} -> {", ".join(changed)}')
                self.counters['completados'] += 1
            else:
                self.counters['sin_cambios'] += 1
            return obj
        obj = model(**{foreign_field: parent, key: value, **data})
        for field, spec in files.items():
            if field not in {f.name for f in model._meta.concrete_fields}:
                continue
            rel, kind = (spec if isinstance(spec, tuple) else (spec, 'image'))
            if self._asset(rel, kind):
                setattr(obj, field, self._file_value(rel, kind))
        from django.db.models import FileField
        missing = [f.name for f in model._meta.concrete_fields if isinstance(f, FileField)
                   and not f.blank and not _safe_get_field(obj, f.name)]
        missing += [f.name for f in model._meta.concrete_fields if
                    not f.blank and not f.primary_key and not f.auto_created and
                    not getattr(f, 'auto_now', False) and not getattr(f, 'auto_now_add', False) and
                    not isinstance(f, FileField) and _blank(_safe_get_field(obj, f.name))]
        if missing:
            self._log('PENDIENTE', f'{name}: {value} sin {", ".join(dict.fromkeys(missing))}')
            self.counters['omitidos'] += 1
            return None
        if self.apply:
            obj.full_clean()
            obj.save()
        self._log('CREAR' if self.apply else 'CREARÍA', f'{name}: {value}')
        self.counters['creados'] += 1
        return obj

    def _seed(self):
        self._seed_core()
        self._seed_home_about()
        self._seed_genetics()
        self._seed_quality()
        self._seed_products()
        self._seed_facilities()
        self._seed_team_partners_news()
        self._seed_contact()
        self._log('NOTA', 'ContactMessage no se modifica: jamás generar consultas de clientes ficticias.')

    def _seed_core(self):
        # Singleton: la imagen de logotipo es obligatoria; los datos de contacto privados no se inventan.
        self.site = self._put('SiteConfiguration', 'company_name', COMPANY, {
            'company_name': COMPANY, 'legal_name': LEGAL,
            'short_description': ('GRAVIOR es una empresa ecuatoriana del sector avícola, fundada en 2015 y con sede en Piñas, '
                                  'El Oro. Su propuesta comercial destaca la genética avícola, la calidad, la bioseguridad y la confianza.'),
            'address': ADMIN_ADDRESS, 'city': CITY, 'province': PROVINCE, 'country': COUNTRY,
            'copyright_text': f'Copyright {timezone.localdate().year}',
            'default_seo_title': 'GRAVIOR | Genética avícola y calidad en Ecuador',
            'default_seo_description': ('Conoce GRAVIOR, empresa avícola ecuatoriana con sede en Piñas, El Oro. '
                                        'Genética avícola, calidad, bioseguridad y acompañamiento comercial.'),
            'whatsapp_message': 'Hola, deseo conocer más sobre las soluciones avícolas de GRAVIOR.',
            'whatsapp_number': self.whatsapp,
        }, files={'logo': 'site/logo.png', 'logo_white': 'site/logo-blanco.png',
                  'isotype': 'site/isotipo.png', 'favicon': 'site/favicon.png'}, singleton=True)

        self._put('SocialNetwork', 'name', 'Instagram', {
            'icon_class': 'fa-brands fa-instagram', 'url': INSTAGRAM, 'order': 1, 'is_active': True,
        })
        ctas = (
            ('header_contact', 'Conversemos sobre tus necesidades', 'Contáctenos', '/contacto/',
             'Conoce nuestras soluciones y comunícate con el equipo de GRAVIOR.'),
            ('home_process', 'Acompañamos cada decisión', 'Solicitar información', '/contacto/',
             'Conversemos sobre las necesidades de tu proyecto avícola.'),
            ('about_contact', 'Construyamos relaciones de confianza', 'Hablar con un asesor', '/contacto/',
             'Descubre la propuesta de valor de GRAVIOR y cómo podemos ayudarte.'),
        )
        for i, (code, title, btn, url, text) in enumerate(ctas):
            self._put('CallToAction', 'code', code, {
                'title': title, 'text': text, 'button_text': btn, 'button_url': url, 'is_active': True,
            })
        # No se inventan cuentas: se crea un registro si existe ya una dirección aprobada en SiteConfiguration.
        if self.site and getattr(self.site, 'main_email', ''):
            self._put('CorporateEmail', 'email', self.site.main_email, {
                'label': 'Información general', 'email_type': 'info', 'order': 1,
            })
        for entry in self.extra.get('corporate_emails', []):
            email = str(entry.get('email', '')).strip()
            if email:
                self._put('CorporateEmail', 'email', email, {
                    'label': entry.get('label', 'Contacto'), 'email_type': entry.get('email_type', 'otro'),
                    'order': entry.get('order', 0),
                })

    def _seed_home_about(self):
        self._put('AboutPage', 'page_title', 'Nosotros', {
            'page_title': 'Nosotros',
            'intro': 'Experiencia y compromiso con la avicultura ecuatoriana',
            'company_description': ('Fundada el 22 de septiembre de 2015, GRAVIOR es una empresa ecuatoriana con sede en Piñas, '
                                    'provincia de El Oro. Su actividad forma parte del sector avícola y su propuesta está orientada '
                                    'a brindar soluciones de genética avícola con énfasis en calidad, bioseguridad y confianza.'),
            'vision_section_label': 'Nuestra visión',
            'value_proposition': ('Aportar al fortalecimiento del sector avícola mediante una propuesta empresarial que prioriza '
                                  'la calidad, la eficiencia, la información técnica y la cercanía comercial.'),
            'vision': ('Ser una empresa reconocida por su compromiso con la calidad, la confianza y la evolución '
                       'de las soluciones avícolas en Ecuador.'),
            'purpose': ('Generar valor para productores y empresas avícolas mediante relaciones responsables y '
                        'un enfoque de mejora continua.'),
            'work_title': 'Lo que hacemos',
            'work_description': ('Una propuesta que integra genética avícola, orientación comercial y atención '
                                 'a las necesidades de productores y empresas.'),
            'why_label': '¿Por qué GRAVIOR?',
            'why_title': 'Experiencia y confianza para el sector avícola',
            'client_commitment': ('Buscamos desarrollar relaciones duraderas, con comunicación clara y atención '
                                  'a los requerimientos de cada cliente.'),
            'team_title': 'Personas comprometidas con el desarrollo avícola',
            'seo_title': 'Nosotros | Historia y propuesta empresarial GRAVIOR',
            'seo_description': ('Conoce la trayectoria de GRAVIOR, empresa avícola fundada en 2015 en Piñas, El Oro. '
                                'Compromiso con la genética avícola, la calidad y la confianza.'),
        }, singleton=True)
        values = (
            ('Genética avícola', 'Presentamos soluciones de genética avícola orientadas a las necesidades del sector productivo.', 'bi bi-diagram-3'),
            ('Calidad', 'La calidad guía nuestra comunicación, la atención comercial y el enfoque de trabajo.', 'bi bi-award'),
            ('Bioseguridad', 'Reconocemos la bioseguridad como un eje esencial de una producción avícola responsable.', 'bi bi-shield-check'),
            ('Acompañamiento', 'Promovemos una relación cercana con clientes y aliados para resolver sus necesidades.', 'bi bi-people'),
        )
        for i, (name, desc, icon) in enumerate(values, 1):
            self._put('CorporateValue', 'name', name, {'description': desc, 'icon_class': icon, 'order': i})

        diffs = (
            ('Calidad', 'Enfoque empresarial que prioriza la calidad y la confianza en cada relación comercial.', 'bi bi-patch-check'),
            ('Bioseguridad', 'Compromiso con una visión de manejo responsable y prevención en el sector avícola.', 'bi bi-shield-check'),
            ('Eficiencia', 'Soluciones orientadas a facilitar decisiones productivas con información relevante.', 'bi bi-graph-up-arrow'),
            ('Acompañamiento', 'Atención comercial cercana y comunicación clara con productores y empresas.', 'bi bi-headset'),
        )
        for i, (name, desc, icon) in enumerate(diffs, 1):
            self._put('Differential', 'title', name, {'description': desc, 'icon_class': icon, 'order': i})
        for i, (number, title, description) in enumerate((
            ('01', 'Escuchamos', 'Conocemos las necesidades y objetivos de cada consulta comercial.'),
            ('02', 'Orientamos', 'Compartimos información sobre nuestras propuestas y alternativas disponibles.'),
            ('03', 'Acompañamos', 'Facilitamos la comunicación para el seguimiento de los requerimientos recibidos.'),
        ), 1):
            self._put('ProcessStep', 'number', number, {
                'title': title, 'description': description, 'order': i, 'is_active': True,
            })
        # Dato estable confirmado: año de fundación, nunca cifras de producción o personal.
        self._put('Statistic', 'title', 'Año de fundación', {
            'value': FOUNDATION.year, 'description': 'Constitución de GRAVIOR en Ecuador.',
            'order': 1, 'show_home': True, 'show_about': True,
        })
        slider_model = self._model('HeroSlide')
        if slider_model is not None:
            if slider_model.objects.exists():
                for item in slider_model.objects.all():
                    self._put('HeroSlide', 'title', item.title, {
                        'highlight_text': 'GRAVIOR', 'eyebrow': 'Genética avícola',
                        'description': 'Conoce la propuesta de GRAVIOR para el sector avícola ecuatoriano.',
                        'primary_button_text': 'Solicitar información', 'primary_button_url': '/contacto/',
                    }, instance=item)
            else:
                for i, (title, eyebrow, desc) in enumerate((
                    ('Genética que impulsa el futuro', 'Genética avícola',
                     'Calidad, visión productiva y confianza para productores y empresas avícolas.'),
                    ('Calidad en cada etapa', 'Calidad y bioseguridad',
                     'Una propuesta empresarial orientada a generar confianza en el sector avícola.'),
                    ('Crecemos con el sector avícola', 'Experiencia desde 2015',
                     'Desde Piñas, El Oro, contribuimos al fortalecimiento de la avicultura ecuatoriana.'),
                ), 1):
                    self._put('HeroSlide', 'title', title, {
                        'eyebrow': eyebrow, 'highlight_text': 'GRAVIOR', 'description': desc,
                        'primary_button_text': 'Solicitar información', 'primary_button_url': '/contacto/',
                        'order': i, 'is_active': True,
                    }, files={'desktop_image': f'home/slide-{i:02d}.webp'})

    def _seed_genetics(self):
        self._put('GeneticsPage', 'page_title', 'Genética avícola', {
            'page_title': 'Genética avícola',
            'headline': 'Genética para construir una producción avícola eficiente',
            'intro_text': 'Información y soluciones genéticas orientadas a acompañar decisiones de',
            'intro_highlight': 'producción avícola.',
            'seo_title': 'Genética avícola | GRAVIOR Ecuador',
            'seo_description': ('Conoce el enfoque de GRAVIOR en genética avícola y la presentación de Cobb500, '
                                'con información orientativa y acceso a documentación autorizada.'),
        }, singleton=True)
        line = self._put('GeneticLine', 'name', 'Cobb500', {
            'brand_name': 'Cobb',
            'summary': 'Genética avícola con información para apoyar decisiones de producción',
            'description': ('Cobb500 es una línea genética de referencia dentro del sector avícola. '
                            'GRAVIOR presenta información general sobre esta genética y facilita el contacto '
                            'para solicitar documentación técnica y orientación comercial. '
                            'Los parámetros de desempeño deben consultarse en fichas técnicas oficiales vigentes.'),
            'application': ('Consulta la documentación oficial disponible para valorar su aplicación '
                            'de acuerdo con las condiciones de cada operación avícola.'),
            'is_featured': True, 'order': 1,
            'seo_title': 'Cobb500 | Genética avícola GRAVIOR',
            'seo_description': ('Conoce información general de Cobb500 y consulta sobre '
                                'documentación técnica y soluciones de genética avícola en GRAVIOR.'),
        }, files={'main_image': 'genetics/cobb500.webp', 'brand_logo': 'partners/cobb-logo.png'},
            aliases=('Cobb 500', 'COBB500'))
        if line:
            features = (
                ('Eficiencia productiva', 'El análisis de eficiencia debe basarse en objetivos y documentación técnica oficial.', 'bi bi-graph-up-arrow'),
                ('Uniformidad', 'La uniformidad es un criterio relevante en la evaluación y el manejo de lotes avícolas.', 'bi bi-grid-3x3-gap'),
                ('Manejo responsable', 'El desempeño requiere considerar ambiente, nutrición, manejo y bienestar animal.', 'bi bi-heart-pulse'),
                ('Información técnica', 'Las recomendaciones y cifras específicas deben verificarse en los manuales vigentes.', 'bi bi-journal-text'),
            )
            for i, (title, desc, icon) in enumerate(features, 1):
                self._child('GeneticFeature', 'genetic_line', line, 'title', title,
                            {'description': desc, 'icon_class': icon, 'order': i})
        tech = (
            ('Panorama general', [
                ('Genética Cobb500', 'Conoce las características generales de Cobb500 y los criterios que deben considerarse al evaluar una línea genética.'),
                ('Evaluación productiva', 'Los indicadores técnicos requieren analizarse con objetivos definidos, manejo adecuado y fuentes oficiales actualizadas.'),
            ]),
            ('Manejo responsable', [
                ('Bioseguridad', 'La prevención y las buenas prácticas de bioseguridad son relevantes en los sistemas de producción avícola.'),
                ('Bienestar y ambiente', 'El ambiente, la nutrición y el bienestar animal forman parte del contexto de cualquier evaluación productiva.'),
            ]),
            ('Documentación', [
                ('Consulta de fichas', 'Solicita documentación técnica autorizada y actualizada antes de tomar decisiones sobre parámetros de desempeño.'),
            ]),
        )
        for i, (tab_title, items) in enumerate(tech, 1):
            sect = self._put('GeneticTechnicalSection', 'title', tab_title,
                             {'genetic_line': line, 'order': i, 'is_active': True})
            for j, (name, desc) in enumerate(items, 1):
                self._child('GeneticTechnicalItem', 'section', sect, 'title', name, {
                    'label': f'{j:02d}', 'description': desc, 'badge_text': 'GRAVIOR',
                    'source_name': 'GRAVIOR', 'source_role': 'Contenido informativo',
                    'order': j, 'is_active': True,
                })
        for i, entry in enumerate(self.extra.get('genetic_documents', []), 1):
            if not isinstance(entry, dict) or not entry.get('title'):
                continue
            model = self._model('GeneticLine')
            parent = self._find(model, 'name', entry.get('genetic_line', 'Cobb500'), ('Cobb 500',)) if model else None
            if parent is None and _normal(entry.get('genetic_line', 'Cobb500')) == 'cobb500':
                parent = line
            if parent:
                self._child('GeneticDocument', 'genetic_line', parent, 'title', entry['title'], {
                    'document_type': entry.get('document_type', 'ficha'), 'order': i,
                }, files={'file': (entry.get('file', ''), 'pdf')})
        if not self.extra.get('genetic_documents'):
            self._log('PENDIENTE', 'GeneticDocument: aportar PDF oficiales autorizados; nunca se inventan fichas técnicas.')

    def _seed_quality(self):
        self._put('QualityPage', 'page_title', 'Calidad y bioseguridad', {
            'page_title': 'Calidad y bioseguridad',
            'intro': 'Calidad y bioseguridad como ejes de una visión productiva responsable',
            'description': ('Para GRAVIOR, la calidad y la bioseguridad forman parte de una propuesta '
                            'orientada a generar confianza y fortalecer relaciones con el sector avícola.'),
            'quality_commitment': ('Promovemos una visión de trabajo que valora la calidad, '
                                   'la responsabilidad y la atención a las necesidades de nuestros clientes.'),
            'biosecurity_approach': ('Reconocemos la importancia de la prevención y las prácticas de '
                                     'bioseguridad para los sistemas de producción avícola.'),
            'cta_text': 'Solicita información sobre nuestra propuesta',
            'cta_url': '/contacto/',
            'intro_eyebrow': 'Nuestro compromiso',
            'intro_heading': 'Una visión responsable de la producción avícola',
            'secondary_cta_text': 'Contactar a GRAVIOR', 'secondary_cta_url': '/contacto/',
            'proof_highlight': 'Compromiso con la calidad',
            'proof_caption': 'Una propuesta que prioriza confianza y mejora continua.',
            'cards_heading': 'Principios que orientan nuestro trabajo',
            'cards_description': 'Calidad, prevención y cercanía comercial como parte de nuestra propuesta.',
            'seo_title': 'Calidad y bioseguridad | GRAVIOR',
            'seo_description': ('Conoce el compromiso de GRAVIOR con la calidad, '
                                'la bioseguridad y una visión responsable del sector avícola.'),
        }, files={'main_image': 'quality/portada.webp'}, singleton=True)
        areas = (
            ('Calidad', 'La calidad es un principio central de nuestra propuesta empresarial y comercial.', 'bi bi-patch-check',
             [('Atención a requisitos', 'Escuchamos las necesidades comerciales y la información solicitada por cada cliente.'),
              ('Mejora continua', 'Valoramos la revisión y la mejora de la forma en que presentamos nuestras soluciones.')]),
            ('Bioseguridad', 'La prevención y el manejo responsable son aspectos esenciales para el sector avícola.', 'bi bi-shield-check',
             [('Prevención', 'Reconocemos la importancia de reducir riesgos mediante buenas prácticas de manejo.'),
              ('Información responsable', 'Facilitamos orientación general y remitimos a documentación técnica autorizada.')]),
            ('Eficiencia', 'La toma de decisiones informadas contribuye a un enfoque productivo más eficiente.', 'bi bi-speedometer2',
             [('Análisis', 'Consideramos la información relevante para comprender las necesidades de cada consulta.'),
              ('Orientación', 'Comunicamos las alternativas y canales de atención disponibles.')]),
            ('Confianza', 'Buscamos construir relaciones comerciales claras y duraderas.', 'bi bi-people',
             [('Comunicación', 'Promovemos una relación cercana con productores y empresas del sector.'),
              ('Acompañamiento', 'Facilitamos el contacto y seguimiento de los requerimientos recibidos.')]),
        )
        for i, (name, desc, icon, steps) in enumerate(areas, 1):
            area = self._put('QualityArea', 'name', name, {
                'description': desc, 'card_description': desc[:180], 'icon_class': icon,
                'order': i, 'link_url': '/contacto/',
            })
            for j, (title, detail) in enumerate(steps, 1):
                self._child('QualityStep', 'quality_area', area, 'title', title,
                            {'number': f'{j:02d}', 'description': detail, 'order': j})

    def _seed_products(self):
        cat = self._put('ProductCategory', 'name', 'Genética avícola', {
            'description': ('Presentación informativa de soluciones genéticas del sector avícola. '
                            'Disponibilidad, especificaciones y documentación sujetos a confirmación comercial.'),
            'order': 1,
        })
        if cat:
            prod = self._put('Product', 'name', 'Cobb500', {
                'category': cat, 'brand': 'Cobb',
                'summary': 'Línea genética avícola con información técnica y asesoría comercial.',
                'description': ('Conoce la presentación comercial de Cobb500 a través de GRAVIOR. '
                                'Consulta la disponibilidad, características y documentación autorizada '
                                'antes de tomar decisiones de compra o producción.'),
                'application': ('Para su aplicación se recomienda revisar la documentación técnica vigente '
                                'y las condiciones de manejo de cada operación.'),
                'benefits': ('Acceso a información sobre la línea genética y canales de orientación comercial. '
                             'Los rendimientos específicos requieren documentación técnica oficial.'),
                'inquiry_button_text': 'Solicitar información', 'is_featured': True, 'order': 1,
                'seo_title': 'Cobb500 | Productos GRAVIOR',
                'seo_description': 'Conoce Cobb500 y consulta por soluciones de genética avícola y documentación técnica en GRAVIOR.',
            }, files={'main_image': 'products/cobb500.webp', 'banner_image': 'products/cobb500-banner.webp'},
                aliases=('Cobb 500',))
            if prod:
                for i, (title, desc) in enumerate((
                    ('Información técnica', 'Consulta documentación autorizada para conocer las características y los parámetros de referencia.'),
                    ('Orientación comercial', 'Comunícate con GRAVIOR para conocer la propuesta comercial y disponibilidad.'),
                    ('Manejo responsable', 'Considera los factores de nutrición, ambiente y bioseguridad en toda evaluación productiva.'),
                ), 1):
                    self._child('ProductFeature', 'product', prod, 'title', title,
                                {'description': desc, 'order': i})
        # Producto Ross: no se agrega automáticamente; proforma lo menciona,
        # pero se requiere validar catálogo, relaciones comerciales y foto.
        self._log('PENDIENTE', 'Ross: confirmar línea comercial, datos, imagen y documentación autorizada.')
        for i, entry in enumerate(self.extra.get('products', []), 2):
            if not isinstance(entry, dict) or not entry.get('name'):
                continue
            category = self._put('ProductCategory', 'name', entry.get('category', 'Genética avícola'),
                                 {'description': entry.get('category_description', ''), 'order': i})
            if category:
                prod = self._put('Product', 'name', entry['name'], {
                    'category': category, 'brand': entry.get('brand', ''),
                    'summary': entry.get('summary', ''), 'description': entry.get('description', ''),
                    'application': entry.get('application', ''), 'benefits': entry.get('benefits', ''),
                    'inquiry_button_text': 'Solicitar información', 'order': i,
                }, files={'main_image': entry.get('main_image', ''),
                          'banner_image': entry.get('banner_image', '')})
                if prod:
                    for j, feat in enumerate(entry.get('features', []), 1):
                        if isinstance(feat, dict) and feat.get('title'):
                            self._child('ProductFeature', 'product', prod, 'title', feat['title'],
                                        {'description': feat.get('description', ''), 'order': j})

        product_model = self._model('Product')
        for i, entry in enumerate(self.extra.get('product_documents', []), 1):
            if not isinstance(entry, dict) or not entry.get('title') or product_model is None:
                continue
            parent = self._find(product_model, 'name', entry.get('product', 'Cobb500'), ('Cobb 500',))
            if parent:
                self._child('ProductDocument', 'product', parent, 'title', entry['title'], {
                    'document_type': entry.get('document_type', 'ficha'), 'order': i,
                }, files={'file': (entry.get('file', ''), 'pdf')})
        if not self.extra.get('product_documents'):
            self._log('PENDIENTE', 'ProductDocument: faltan PDF de producto autorizados.')

    def _seed_facilities(self):
        for i, (name, desc) in enumerate((
            ('Infraestructura', 'Presentación de las instalaciones productivas de GRAVIOR en Piñas, El Oro.'),
            ('Bioseguridad', 'Espacios relacionados con un manejo responsable en el contexto avícola.'),
            ('Operación y tecnología', 'Imágenes autorizadas de las áreas e infraestructura productiva.'),
        ), 1):
            self._put('FacilityCategory', 'name', name, {'order': i})
        for i, entry in enumerate(self.extra.get('facilities', []), 1):
            if not isinstance(entry, dict) or not entry.get('title'):
                continue
            cat = self._put('FacilityCategory', 'name', entry.get('category', 'Infraestructura'), {'order': i})
            if cat:
                fac = self._put('Facility', 'title', entry['title'], {
                    'category': cat, 'summary': entry.get('summary', ''),
                    'description': entry.get('description', ''), 'public_location': PRODUCTION_ADDRESS + ', Piñas, El Oro',
                    'order': i, 'is_featured': bool(entry.get('is_featured', False)),
                }, files={'main_image': entry.get('main_image', '')})
                if fac:
                    for j, item in enumerate(entry.get('gallery', []), 1):
                        if not isinstance(item, dict) or not item.get('image'):
                            continue
                        rel = item['image']
                        # Galería: identificar por el nombre guardado del archivo si ya está presente.
                        gm = self._model('FacilityGallery')
                        if gm is None:
                            continue
                        caption = item.get('caption', '') or Path(rel).stem.replace('-', ' ').replace('_', ' ').title()
                        if self.apply and fac.pk and gm.objects.filter(facility=fac, caption__iexact=caption).exists():
                            continue
                        img = self._file_value(rel)
                        if img is None:
                            self._log('PENDIENTE', f'Fotografía de galería no encontrada: {rel}')
                            continue
                        if self.apply:
                            gallery = gm(facility=fac, image=img, caption=caption, order=j)
                            gallery.full_clean()
                            gallery.save()
                        self._log('CREAR' if self.apply else 'CREARÍA', f'FacilityGallery: {fac} -> {rel}')
                        self.counters['creados'] += 1

    def _seed_team_partners_news(self):
        for i, entry in enumerate(self.extra.get('team_members', []), 1):
            if not isinstance(entry, dict) or not entry.get('name'):
                continue
            self._put('TeamMember', 'name', entry['name'], {
                'position': entry.get('position', ''),
                'specialty': entry.get('specialty', ''),
                'short_bio': entry.get('short_bio', ''),
                'order': i, 'is_active': bool(entry.get('is_active', True)),
                # No cargar datos de contacto personales automáticamente.
            }, files={'photo': entry.get('photo', '')})
        for i, entry in enumerate(self.extra.get('partners', []), 1):
            if not isinstance(entry, dict) or not entry.get('name'):
                continue
            self._put('Partner', 'name', entry['name'], {
                'description': entry.get('description', ''),
                'alliance_type': entry.get('alliance_type', ''),
                'website': entry.get('website', ''),
                'order': i, 'is_active': bool(entry.get('is_active', True)),
            }, files={'logo': entry.get('logo', '')})
        for i, name in enumerate(('Actualidad GRAVIOR', 'Artículos informativos', 'Sector avícola'), 1):
            self._put('PostCategory', 'name', name, {'order': i})
        for i, entry in enumerate(self.extra.get('posts', []), 1):
            if not isinstance(entry, dict) or not entry.get('title'):
                continue
            cat = self._put('PostCategory', 'name', entry.get('category', 'Artículos informativos'), {'order': i})
            if cat:
                # Borrador de manera predeterminada; publicación solo si entrada lo autoriza.
                self._put('Post', 'title', entry['title'], {
                    'category': cat,
                    'excerpt': entry.get('excerpt', ''), 'content': entry.get('content', ''),
                    'author': entry.get('author', ''), 'is_featured': bool(entry.get('is_featured', False)),
                    'is_published': bool(entry.get('is_published', False)),
                    'seo_title': entry.get('seo_title', ''),
                    'seo_description': entry.get('seo_description', ''),
                }, files={'main_image': entry.get('main_image', ''), 'thumbnail': entry.get('thumbnail', '')})
        if not self.extra.get('team_members'):
            self._log('PENDIENTE', 'TeamMember: nombres, cargos, biografías y fotos autorizados.')
        if not self.extra.get('partners'):
            self._log('PENDIENTE', 'Partner: logos y descripción de relación autorizados (Cobb mencionado en el brief).')
        if not self.extra.get('posts'):
            self._log('PENDIENTE', 'Post: se necesitan noticias reales o artículos aprobados con su imagen; no se inventan novedades.')

    def _seed_contact(self):
        for i, reason in enumerate((
            'Información general', 'Genética avícola', 'Productos',
            'Calidad y bioseguridad', 'Alianzas comerciales', 'Instalaciones',
        ), 1):
            self._put('ContactReason', 'name', reason, {'order': i, 'is_active': True})
