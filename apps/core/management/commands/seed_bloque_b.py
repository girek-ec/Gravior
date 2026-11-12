"""Carga los contenidos de ejemplo del Bloque B (Empresa, Genética, Calidad y bioseguridad).

    python manage.py seed_bloque_b                 # crea lo que falta, no toca lo existente
    python manage.py seed_bloque_b --fill-blanks   # además completa campos vacíos

Los textos corporativos se basan en el brief y la maqueta. La sección Genética
usa la documentación técnica Cobb500 proporcionada para describir la línea, sus
atributos, documentos y las pestañas técnicas de la plantilla Schedule, sin presentar
metas técnicas como resultados propios de GRAVIOR.
"""

from pathlib import Path
from django.conf import settings
from django.core.management import call_command
from apps.calidad.models import QualityArea, QualityPage, QualityStep
from apps.core.seeding import SeedCommand
from apps.empresa.models import AboutPage, CorporateValue
from apps.genetica.models import GeneticDocument, GeneticFeature, GeneticLine, GeneticsPage

ABOUT_PAGE = {
    'page_title': 'Nosotros',
    'intro': 'Impulsamos el desarrollo avícola con conocimiento y respaldo técnico',
    'company_description': (
        'GRAVIOR es una empresa del sector avícola dedicada a la producción y comercialización de genética '
        'avícola de alto valor. Trabajamos bajo criterios de calidad, bioseguridad, eficiencia productiva y '
        'compromiso con nuestros clientes.'
    ),
    'vision_section_label': 'Nuestra visión',
    'value_proposition': 'Conectamos genética, manejo y acompañamiento técnico',
    'vision': (
        'Consolidarnos como una marca avícola sólida, confiable, moderna y técnicamente respaldada, con '
        'visión de futuro y capacidad de crecer junto a nuestros clientes.'
    ),
    'solutions_button_text': 'Conoce nuestras soluciones',
    'video_button_text': 'Conoce nuestras instalaciones',
    'purpose': (
        'Ser un aliado estratégico para nuestros clientes y aportar al crecimiento y fortalecimiento de la '
        'avicultura en Ecuador.'
    ),
    'work_title': 'Lo que hacemos',
    'work_description': 'Soluciones pensadas para acompañar la producción avícola de forma integral.',
    'why_label': '¿Por qué GRAVIOR?',
    'why_title': 'Decisiones técnicas con visión productiva',
    'client_commitment': (
        'Nuestro enfoque parte del análisis de cada operación para proponer soluciones alineadas con '
        'productividad, sanidad, manejo, bienestar y mejora continua.'
    ),
    'team_title': 'Conocimiento aplicado para acompañar el desarrollo avícola',
    'team_button_text': 'Conoce nuestro equipo técnico',
    'seo_title': 'Nosotros | GRAVIOR',
    'seo_description': (
        'Conoce GRAVIOR, una empresa avícola orientada a soluciones integrales en genética, calidad, '
        'bioseguridad y acompañamiento técnico.'
    ),
}

CORPORATE_VALUES = [
    {'name': 'Genética avícola', 'icon_class': 'bi bi-heart-fill', 'order': 1,
     'description': 'Seleccionamos soluciones genéticas orientadas a expresar potencial productivo con manejo adecuado.'},
    {'name': 'Calidad y bioseguridad', 'icon_class': 'bi bi-shield-fill-check', 'order': 2,
     'description': 'Promovemos protocolos y buenas prácticas que ayudan a reducir riesgos y fortalecer la seguridad sanitaria.'},
    {'name': 'Asesoría técnica', 'icon_class': 'bi bi-people-fill', 'order': 3,
     'description': 'Acompañamos al productor con análisis, seguimiento y recomendaciones aplicadas a su realidad productiva.'},
    {'name': 'Manejo y producción', 'icon_class': 'bi bi-clipboard-check', 'order': 4,
     'description': 'Integramos criterios de manejo, ambiente y eficiencia para apoyar una producción consistente.'},
    {'name': 'Instalaciones', 'icon_class': 'bi bi-gear-fill', 'order': 5,
     'description': 'Valoramos infraestructura funcional, tecnificada y alineada con las exigencias de la avicultura moderna.'},
    {'name': 'Sostenibilidad', 'icon_class': 'bi bi-hand-thumbs-up-fill', 'order': 6,
     'description': 'Impulsamos eficiencia, bienestar y mejora continua como parte de una visión responsable de producción.'},
]

GENETICS_PAGE = {
    'page_title': 'Genética avícola',
    'headline': 'Potencial genético respaldado por información técnica',
    'intro_text': 'Información técnica, manejo y documentación para acompañar decisiones de',
    'intro_highlight': 'producción avícola.',
    'counter_documents_label': 'Documentos técnicos',
    'counter_sections_label': 'Áreas técnicas',
    'cta_badge': 'Soporte técnico',
    'cta_prefix': 'Consulta la documentación técnica y conoce más sobre',
    'cta_highlight': 'Cobb500',
    'cta_suffix': 'con el equipo de GRAVIOR.',
    'cta_url': '/contacto/',
    'seo_title': 'Genética avícola Cobb500 | GRAVIOR',
    'seo_description': 'Información técnica de genética Cobb500, desempeño, nutrición, crianza, bioseguridad y manejo para productores avícolas.',
}
GENETIC_LINES = [
    {
        'name': 'Cobb500',
        'brand_name': 'Cobb',
        'summary': 'Eficiencia, productividad, robustez y uniformidad para expresar el potencial genético',
        'description': (
            'GRAVIOR trabaja con genética Cobb500 para pollo de engorde. La documentación técnica de Cobb establece '
            'objetivos de desempeño y rendimiento, recomendaciones nutricionales y lineamientos de manejo destinados '
            'a ayudar a expresar el potencial de la línea bajo condiciones productivas adecuadas. El desempeño puede '
            'variar según las condiciones locales, por lo que el manejo, la nutrición, el ambiente y el acompañamiento '
            'técnico son determinantes.'
        ),
        'application': 'Genética Cobb500 orientada a pollo de engorde, respaldada por objetivos de desempeño, nutrición y manejo técnico.',
        'is_featured': True,
        'order': 1,
        'seo_title': 'Cobb500 | Genética avícola GRAVIOR',
        'seo_description': 'Información sobre genética Cobb500, objetivos de desempeño, nutrición y manejo técnico para pollo de engorde.',
        'features': [
            ('Eficiencia productiva', 'Avances genéticos relacionados con crecimiento, ganancia de peso y conversión alimenticia, siempre vinculados a un manejo adecuado.', 'bi bi-graph-up-arrow'),
            ('Uniformidad', 'La documentación técnica de Cobb destaca una mayor uniformidad corporal como parte de los avances de la genética avícola moderna.', 'bi bi-patch-check-fill'),
            ('Robustez', 'Los pollos de engorde modernos se describen como más eficientes, productivos y robustos que generaciones anteriores.', 'bi bi-shield-fill-check'),
            ('Viabilidad y bienestar', 'El desarrollo genético considera viabilidad y bienestar, junto con mejoras relacionadas con función cardiovascular y resistencia esquelética.', 'bi bi-heart-fill'),
            ('Nutrición y rendimiento', 'Cobb500 dispone de objetivos de desempeño y recomendaciones nutricionales destinadas a apoyar el logro de las metas productivas.', 'bi bi-clipboard-data-fill'),
            ('Manejo técnico', 'La guía de manejo Cobb integra bioseguridad, preparación de caseta, recibo, crecimiento, nutrición, agua y ventilación como factores esenciales para expresar el potencial genético.', 'bi bi-people-fill'),
        ],
        'documents': [
            ('Cobb500 Pollo de Engorde – Suplemento Informativo Sobre Rendimiento y Nutrición (2022)', GeneticDocument.DocumentType.DATASHEET, 'cobb500-rendimiento-nutricion-2022.pdf'),
            ('Desarrollo óptimo de pollos de engorde', GeneticDocument.DocumentType.GUIDE, 'desarrollo-optimo-pollos-engorde.pdf'),
            ('Guía de crianza para el óptimo desarrollo de aves reproductoras', GeneticDocument.DocumentType.GUIDE, 'guia-crianza-aves-reproductoras.pdf'),
            ('Guía de manejo – Pollos de engorde Cobb', GeneticDocument.DocumentType.MANUAL, 'guia-manejo-pollos-engorde-cobb.pdf'),
        ],
    },
]
GENETICS_DOCUMENTS_DIR = Path(settings.BASE_DIR) / 'apps' / 'core' / 'seed_assets' / 'genetica'

QUALITY_PAGE = {
    'page_title': 'Calidad y bioseguridad',
    'intro': 'Acompañamiento para fortalecer cada etapa productiva',
    'description': 'Soluciones pensadas para la realidad de cada operación.',
    'quality_commitment': (
        'Trabajamos con criterios de consistencia, precisión y operación profesional, revisando cada proceso '
        'junto al productor.'
    ),
    'biosecurity_approach': (
        'Entendemos la bioseguridad como prevención, control y responsabilidad: un conjunto de prácticas que '
        'protege la continuidad y la estabilidad de la operación avícola.'
    ),
    'cta_text': 'Conversemos sobre las necesidades de tu operación avícola.',
    'cta_url': '/contacto/',
    'seo_title': 'Calidad y bioseguridad | GRAVIOR',
    'seo_description': (
        'Conoce el enfoque de GRAVIOR en bioseguridad, manejo, ambiente, alimentación, bienestar, '
        'productividad y acompañamiento técnico para operaciones avícolas.'
    ),
    'images': {'main_image': 'gravior/home/solution-biosecurity.jpg'},
}

QUALITY_AREAS = [
    ('Bioseguridad', 'line-icon-Car-Wheel', 'gravior/home/solution-biosecurity.jpg',
     'Prevención, control y responsabilidad para proteger la continuidad y la estabilidad de cada operación avícola.'),
    ('Manejo', 'line-icon-Gear-2', 'gravior/home/field-main.jpg',
     'Criterios de manejo durante el ciclo productivo para favorecer uniformidad, confort y buen comportamiento del lote.'),
    ('Ambiente', 'line-icon-Sand-watch', 'gravior/home/solution-facilities.jpg',
     'Revisión de temperatura, ventilación, iluminación y cama como parte de un entorno productivo estable.'),
    ('Alimentación', 'line-icon-Gear-2', 'gravior/home/hero-03.jpg',
     'Seguimiento del acceso a alimento y agua y del consumo para orientar decisiones oportunas de manejo.'),
    ('Bienestar', 'line-icon-Sand-watch', 'gravior/home/solution-sustainability.jpg',
     'Observación y buenas prácticas para valorar las condiciones de confort y manejo de las aves.'),
    ('Productividad', 'line-icon-Car-Wheel', 'gravior/home/solution-genetics.jpg',
     'Lectura clara de indicadores de desempeño para planificar y priorizar las mejoras de la operación.'),
    ('Soporte', 'line-icon-Gear-2', 'gravior/home/solution-technical.jpg',
     'Acompañamiento técnico desde el diagnóstico hasta el seguimiento de las recomendaciones acordadas.'),
]

# Etapas tomadas de la maqueta de Calidad y bioseguridad.
QUALITY_STEPS = {
    'Bioseguridad': [
        ('Evaluación de riesgos',
         'Revisamos puntos críticos, flujos de ingreso y condiciones generales para identificar oportunidades de fortalecimiento en bioseguridad.'),
        ('Protocolos de ingreso',
         'Organizamos criterios de acceso, circulación y control orientados a reducir riesgos dentro de la operación avícola.'),
        ('Limpieza y desinfección',
         'Acompañamos la revisión de rutinas de limpieza y desinfección para favorecer procesos más ordenados y consistentes.'),
        ('Seguimiento de medidas',
         'Damos seguimiento a las medidas implementadas y proponemos ajustes según las condiciones observadas en campo.'),
    ],
    'Manejo': [
        ('Recepción y arranque',
         'Acompañamos la preparación y el arranque del lote con atención a condiciones de recepción, confort y adaptación.'),
        ('Densidad y distribución',
         'Revisamos distribución, espacio disponible y condiciones de manejo para favorecer uniformidad y comportamiento adecuado.'),
        ('Consumo y uniformidad',
         'Observamos consumo, peso y uniformidad como referencias para orientar decisiones de manejo durante el ciclo productivo.'),
        ('Rutinas de campo',
         'Apoyamos la organización de rutinas de observación y registro para mantener criterios de trabajo claros y repetibles.'),
    ],
    'Ambiente': [
        ('Temperatura y confort',
         'Revisamos condiciones térmicas y comportamiento de las aves como parte del manejo del ambiente productivo.'),
        ('Ventilación',
         'Evaluamos criterios de ventilación y circulación de aire de acuerdo con la etapa y condiciones de la operación.'),
        ('Iluminación',
         'Acompañamos la revisión de iluminación y programación como elementos que influyen en el comportamiento y manejo del lote.'),
        ('Cama y humedad',
         'Observamos condiciones de cama y humedad para apoyar un entorno productivo más estable y manejable.'),
    ],
    'Alimentación': [
        ('Disponibilidad de alimento',
         'Revisamos disponibilidad, distribución y acceso al alimento como parte del seguimiento diario del lote.'),
        ('Agua de bebida',
         'Acompañamos la revisión del acceso al agua y del funcionamiento general de los sistemas de suministro.'),
        ('Consumo',
         'Analizamos tendencias de consumo para identificar variaciones y apoyar decisiones oportunas de manejo.'),
        ('Eficiencia alimentaria',
         'Integramos datos de consumo y desempeño para orientar una gestión más eficiente de los recursos.'),
    ],
    'Bienestar': [
        ('Observación del comportamiento',
         'Utilizamos la observación del comportamiento como una referencia práctica para valorar condiciones de confort y manejo.'),
        ('Acceso a recursos',
         'Revisamos que las aves dispongan de acceso adecuado a agua, alimento, espacio y condiciones ambientales.'),
        ('Manejo responsable',
         'Promovemos prácticas de manejo cuidadosas y consistentes durante las diferentes etapas del ciclo productivo.'),
        ('Seguimiento de condiciones',
         'Damos seguimiento a las condiciones observadas para apoyar ajustes que favorezcan bienestar y desempeño.'),
    ],
    'Productividad': [
        ('Indicadores clave',
         'Organizamos indicadores de desempeño para disponer de una lectura clara de la evolución del lote.'),
        ('Uniformidad',
         'Revisamos la uniformidad como referencia para el manejo, la planificación y la toma de decisiones productivas.'),
        ('Eficiencia',
         'Relacionamos desempeño y uso de recursos para identificar oportunidades de mejora dentro de la operación.'),
        ('Análisis de resultados',
         'Interpretamos resultados junto al productor para definir prioridades y próximos pasos de mejora.'),
    ],
    'Soporte': [
        ('Diagnóstico inicial',
         'Conocemos la realidad de la operación, sus objetivos y necesidades antes de proponer acciones técnicas.'),
        ('Plan de trabajo',
         'Definimos prioridades y acciones de acompañamiento de acuerdo con las condiciones observadas.'),
        ('Acompañamiento en campo',
         'Realizamos seguimiento técnico orientado a fortalecer la aplicación práctica de las recomendaciones acordadas.'),
        ('Mejora continua',
         'Revisamos avances y oportunidades de ajuste para sostener un proceso de mejora continua.'),
    ],
}

class Command(SeedCommand):
    help = 'Carga los contenidos de ejemplo del Bloque B. Con --fill-blanks completa campos vacíos.'

    def seed(self):
        self.seed_singleton(AboutPage, ABOUT_PAGE, 'Quiénes somos')
        self.seed_collection(CorporateValue, 'Lo que hacemos', 'name', CORPORATE_VALUES)
        self.seed_singleton(GeneticsPage, GENETICS_PAGE, 'Página de genética')
        self.seed_genetics()
        call_command('setup_cobb500', stdout=self.stdout)
        self.seed_singleton(QualityPage, QUALITY_PAGE, 'Página de calidad y bioseguridad')
        self.seed_quality()
        self.stdout.write(self.style.SUCCESS('Bloque B listo.'))

    def seed_genetics(self):
        data = GENETIC_LINES[0]
        line = GeneticLine.objects.filter(brand_name__iexact='Cobb').first()
        if line is None:
            row = {k: v for k, v in data.items() if k not in ('features', 'documents')}
            line = self.build(GeneticLine, row)
            line.save()
            self.report('Líneas genéticas', 1)
        else:
            self.report('Líneas genéticas', 0)
            if self.fill_blanks:
                row = {k: v for k, v in data.items() if k not in ('features', 'documents')}
                self.fill(line, row, 'Línea genética Cobb500')
        self.seed_collection(GeneticFeature, f'Características de «{line.name}»', 'title', [
            {'title': title, 'description': description, 'icon_class': icon, 'order': i}
            for i, (title, description, icon) in enumerate(data['features'], start=1)
        ], genetic_line=line)
        document_rows = []
        for i, (title, document_type, filename) in enumerate(data['documents'], start=1):
            source = GENETICS_DOCUMENTS_DIR / filename
            if source.exists():
                document_rows.append({'title': title, 'document_type': document_type, 'order': i, 'files': {'file': source}})
        if document_rows:
            self.seed_collection(GeneticDocument, f'Documentos de «{line.name}»', 'title', document_rows, genetic_line=line)

    def seed_quality(self):
        rows = [{'name': name, 'icon_class': icon, 'description': text, 'order': i, 'images': {'image': image}}
                for i, (name, icon, image, text) in enumerate(QUALITY_AREAS, start=1)]
        areas = self.seed_collection(QualityArea, 'Áreas de calidad', 'name', rows)
        for name, steps in QUALITY_STEPS.items():
            area = areas.get(name)
            if area is None:
                continue
            self.seed_collection(QualityStep, f'Etapas de «{area.name}»', 'title', [
                {'number': f'{i:02d}', 'title': title, 'description': text, 'order': i}
                for i, (title, text) in enumerate(steps, start=1)
            ], quality_area=area)
