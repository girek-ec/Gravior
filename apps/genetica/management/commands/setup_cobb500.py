from pathlib import Path
from django.conf import settings
from django.core.files import File
from django.core.management.base import BaseCommand
from django.db import transaction
from apps.genetica.models import GeneticDocument, GeneticFeature, GeneticLine, GeneticsPage, GeneticTechnicalItem, GeneticTechnicalSection

PAGE_DEFAULTS = {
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
    'line_section_label': 'Genética Cobb500',
    'line_section_title': 'Genética de alto valor para una producción eficiente',
    'line_primary_button_text': 'Solicitar información',
    'line_primary_button_url': '/contacto/',
    'line_secondary_button_text': 'Ver documentación',
    'line_secondary_button_url': '#genetica-tecnica',
    'line_support_value': 'Cobb500',
    'line_support_text': 'genética respaldada por documentación y manejo técnico.',
    'features_section_title': 'Características de la genética',
    'features_section_description': 'Atributos técnicos que acompañan el potencial productivo de Cobb500.',
    'seo_title': 'Genética avícola Cobb500 | GRAVIOR',
    'seo_description': 'Información técnica de genética Cobb500, desempeño, nutrición, crianza, bioseguridad y manejo para productores avícolas.',
}
LEGACY_PAGE_VALUES = {
    'headline': {'Potencial genético para una producción eficiente'},
}
LINE_DEFAULTS = {
    'name': 'Cobb500',
    'brand_name': 'Cobb',
    'summary': 'Eficiencia, productividad, robustez y uniformidad para expresar el potencial genético',
    'description': ('GRAVIOR trabaja con genética Cobb500 para pollo de engorde. La documentación técnica de Cobb presenta objetivos de desempeño, rendimiento, nutrición y manejo que sirven como referencia para acompañar decisiones productivas. El desempeño depende de las condiciones locales y de la correcta integración de manejo, ambiente, nutrición, bioseguridad y seguimiento técnico.'),
    'application': 'Genética Cobb500 orientada a pollo de engorde, respaldada por documentación técnica de desempeño, nutrición y manejo.',
    'is_featured': True,
    'order': 1,
    'is_active': True,
    'seo_title': 'Cobb500 | Genética avícola GRAVIOR',
    'seo_description': 'Información sobre genética Cobb500, desempeño, nutrición, crianza y manejo técnico para pollo de engorde.',
}
FEATURES = [
    ('Eficiencia productiva', 'Crecimiento, ganancia de peso y conversión alimenticia forman parte de los objetivos técnicos de desempeño de Cobb500.', 'bi bi-graph-up-arrow', '#genetica-tecnica'),
    ('Uniformidad', 'La uniformidad corporal se considera un atributo relevante dentro del desempeño y el manejo del lote.', 'bi bi-patch-check-fill', '#genetica-tecnica'),
    ('Robustez', 'La documentación de Cobb describe avances orientados a aves más eficientes, productivas y robustas.', 'bi bi-shield-fill-check', '#genetica-tecnica'),
    ('Viabilidad y bienestar', 'El desempeño moderno integra viabilidad, bienestar, resistencia esquelética y función cardiovascular.', 'bi bi-heart-fill', '#genetica-tecnica'),
    ('Nutrición y rendimiento', 'Los objetivos de rendimiento se acompañan de recomendaciones nutricionales y de consumo.', 'bi bi-clipboard-data-fill', '#genetica-tecnica'),
    ('Manejo técnico', 'Bioseguridad, preparación de caseta, recibo, crecimiento, nutrición, agua y ventilación son componentes esenciales del manejo.', 'bi bi-people-fill', '#genetica-tecnica'),
]
DOCUMENTS = [
    ('Cobb500 Pollo de Engorde – Suplemento Informativo Sobre Rendimiento y Nutrición (2022)', GeneticDocument.DocumentType.DATASHEET, 'cobb500-rendimiento-nutricion-2022.pdf'),
    ('Desarrollo óptimo de pollos de engorde', GeneticDocument.DocumentType.GUIDE, 'desarrollo-optimo-pollos-engorde.pdf'),
    ('Guía de crianza para el óptimo desarrollo de aves reproductoras', GeneticDocument.DocumentType.GUIDE, 'guia-crianza-aves-reproductoras.pdf'),
    ('Guía de manejo – Pollos de engorde Cobb', GeneticDocument.DocumentType.MANUAL, 'guia-manejo-pollos-engorde-cobb.pdf'),
]
DOC_PERFORMANCE = DOCUMENTS[0][0]
DOC_DEVELOPMENT = DOCUMENTS[1][0]
DOC_BREEDING = DOCUMENTS[2][0]
DOC_MANAGEMENT = DOCUMENTS[3][0]
SECTIONS = [
    ('Cobb500', 'cobb500', [
        ('RENDIMIENTO', 'Objetivos de desempeño', 'COBB500', 'Cobb', 'Rendimiento y nutrición', 'El suplemento Cobb500 reúne metas de desempeño y rendimiento para pollo de engorde y las presenta como referencias técnicas que deben interpretarse según las condiciones locales.', DOC_PERFORMANCE),
        ('EFICIENCIA', 'Crecimiento y conversión alimenticia', 'COBB500', 'Cobb', 'Rendimiento y nutrición', 'El desempeño productivo integra crecimiento, ganancia de peso, consumo y conversión alimenticia; estos indicadores deben analizarse junto con el manejo y la nutrición del lote.', DOC_PERFORMANCE),
        ('UNIFORMIDAD', 'Uniformidad y robustez', 'COBB500', 'Cobb', 'Genética avícola', 'La documentación de Cobb relaciona el progreso genético con mayor uniformidad corporal, resistencia esquelética y aves más eficientes, productivas y robustas.', DOC_PERFORMANCE),
        ('BIENESTAR', 'Viabilidad, bienestar y calidad', 'COBB500', 'Cobb', 'Genética avícola', 'La selección genética moderna también considera viabilidad, bienestar animal, función cardiovascular y características de calidad de carne.', DOC_PERFORMANCE),
    ]),
    ('Incubación', 'incubacion', [
        ('CALIDAD', 'Calidad del pollito', 'COBB', 'Cobb', 'Desarrollo óptimo', 'La calidad inicial del pollito condiciona su arranque. La guía técnica revisa actividad, color, emplume, ombligo, patas y otros criterios de evaluación.', DOC_DEVELOPMENT),
        ('TEMPERATURA', 'Temperatura embrionaria', 'COBB', 'Cobb', 'Desarrollo óptimo', 'El control de la temperatura durante la incubación es determinante para la eclosión, la calidad del pollito y su desempeño posterior.', DOC_DEVELOPMENT),
        ('ECLOSIÓN', 'Ventana de eclosión', 'COBB', 'Cobb', 'Desarrollo óptimo', 'La ventana de eclosión permite evaluar el momento de nacimiento y su relación con hidratación, peso y condición del pollito al salir de la planta.', DOC_DEVELOPMENT),
        ('EVALUACIÓN', 'Evaluación de la calidad', 'COBB', 'Cobb', 'Desarrollo óptimo', 'La evaluación técnica considera reflejo, ombligo, patas, jarrete y defectos para clasificar la condición del pollito y orientar decisiones de manejo.', DOC_DEVELOPMENT),
    ]),
    ('Recepción', 'recepcion', [
        ('PREPARACIÓN', 'Preparación antes de la llegada', 'COBB', 'Cobb', 'Crianza', 'Un buen recibo comienza antes de la llegada de las aves: limpieza, bioseguridad, cama, agua, equipos y condiciones ambientales deben estar preparados.', DOC_BREEDING),
        ('RECIBO', 'Recibo y adaptación', 'COBB', 'Cobb', 'Manejo de pollitos', 'Los primeros días son una etapa crítica. El objetivo es facilitar una transición rápida entre incubadora y granja, con acceso inmediato a agua, alimento y confort.', DOC_BREEDING),
        ('CONSUMO', 'Control de buche y acceso', 'COBB', 'Cobb', 'Crianza', 'La observación del llenado de buche ayuda a verificar que los pollitos hayan encontrado alimento y agua después del encasetamiento.', DOC_BREEDING),
        ('CONFORT', 'Termorregulación inicial', 'COBB', 'Cobb', 'Crianza', 'Durante los primeros días las aves dependen del ambiente para mantener su temperatura, por lo que precalentamiento, piso, cama y comportamiento deben revisarse con atención.', DOC_BREEDING),
    ]),
    ('Nutrición', 'nutricion', [
        ('ALIMENTO', 'Manejo del alimento', 'COBB', 'Cobb', 'Crianza', 'La disponibilidad temprana de alimento, su presentación y el espacio de comedero influyen en consumo, crecimiento y uniformidad del lote.', DOC_BREEDING),
        ('AGUA', 'Manejo del agua', 'COBB', 'Cobb', 'Crianza', 'El agua es un nutriente esencial y debe estar fresca, limpia y disponible desde el alojamiento, con presión y altura adecuadas en los sistemas de bebida.', DOC_BREEDING),
        ('SISTEMAS', 'Sistemas de alimentación', 'COBB', 'Cobb', 'Guía de manejo', 'La guía de manejo incluye configuración y operación de sistemas de alimentación como parte de la preparación de la caseta y el desarrollo del lote.', DOC_MANAGEMENT),
        ('CALIDAD', 'Calidad y sanitización del agua', 'COBB', 'Cobb', 'Guía de manejo', 'La sanitización, limpieza del sistema y análisis del agua forman parte del programa de manejo para sostener un suministro adecuado y reducir riesgos.', DOC_MANAGEMENT),
    ]),
    ('Ambiente', 'ambiente', [
        ('TEMPERATURA', 'Temperatura y confort', 'COBB', 'Cobb', 'Manejo ambiental', 'El manejo de temperatura debe acompañar la edad, densidad, humedad y comportamiento de las aves para mantener condiciones de confort.', DOC_MANAGEMENT),
        ('AIRE', 'Calidad del aire', 'COBB', 'Cobb', 'Crianza', 'La calidad del aire depende de ventilación, humedad y control de gases. La guía de crianza presenta parámetros de referencia para evaluar el ambiente.', DOC_BREEDING),
        ('MÍNIMA', 'Ventilación mínima', 'COBB', 'Cobb', 'Guía de manejo', 'La ventilación mínima permite renovar aire y controlar humedad y gases sin generar corrientes perjudiciales para las aves jóvenes.', DOC_MANAGEMENT),
        ('TÚNEL', 'Ventilación de transición y túnel', 'COBB', 'Cobb', 'Guía de manejo', 'La guía describe ventilación de transición, túnel, enfriamiento evaporativo y ventilación natural como estrategias según edad y condiciones ambientales.', DOC_MANAGEMENT),
    ]),
    ('Bioseguridad', 'bioseguridad', [
        ('BIOSEGURIDAD', 'Bioseguridad de la granja', 'COBB', 'Cobb', 'Guía de manejo', 'La bioseguridad reúne medidas orientadas a prevenir la introducción y propagación de agentes infecciosos dentro de la operación avícola.', DOC_MANAGEMENT),
        ('SANITIZACIÓN', 'Sanitización de la granja', 'COBB', 'Cobb', 'Guía de manejo', 'La limpieza y sanitización forman parte de la preparación entre lotes y deben integrarse con procedimientos consistentes de manejo.', DOC_MANAGEMENT),
        ('VACUNACIÓN', 'Vacunación', 'COBB', 'Cobb', 'Guía de manejo', 'La vacunación aparece integrada dentro del programa general de salud, bioseguridad y manejo de la granja.', DOC_MANAGEMENT),
        ('REGISTROS', 'Registros y seguimiento', 'COBB', 'Cobb', 'Guía de manejo', 'El mantenimiento de registros permite documentar condiciones, consumos, resultados y eventos para facilitar seguimiento y toma de decisiones.', DOC_MANAGEMENT),
    ]),
    ('Documentos', 'documentos', [
        ('PDF 01', 'Rendimiento y nutrición Cobb500', 'PDF', 'Cobb', 'Suplemento 2022', 'Objetivos de desempeño, rendimiento y recomendaciones nutricionales para pollos de engorde Cobb500.', DOC_PERFORMANCE),
        ('PDF 02', 'Desarrollo óptimo de pollos de engorde', 'PDF', 'Cobb', 'Guía práctica', 'Guía sobre incubación, transporte, crianza, ambiente, alimentación, agua, iluminación y control del desarrollo temprano.', DOC_DEVELOPMENT),
        ('PDF 03', 'Crianza de aves reproductoras', 'PDF', 'Cobb', 'Guía de crianza', 'Documento técnico sobre recepción, alimentación, agua, luz, temperatura, ventilación y desarrollo de aves reproductoras.', DOC_BREEDING),
        ('PDF 04', 'Manejo de pollos de engorde Cobb', 'PDF', 'Cobb', 'Guía de manejo', 'Manual integral con bioseguridad, preparación de caseta, recibo, crecimiento, nutrición, agua, ventilación, captura y registros.', DOC_MANAGEMENT),
    ]),
]

class Command(BaseCommand):
    help = 'Configura la página Genética fiel a la plantilla Schedule de Crafto y carga Cobb500, 7 pestañas técnicas, 28 contenidos y 4 PDF.'
    @transaction.atomic
    def handle(self, *args, **options):
        page = GeneticsPage.get_current()
        if page is None:
            page = GeneticsPage.objects.create(**PAGE_DEFAULTS)
        else:
            for field, value in PAGE_DEFAULTS.items():
                current = getattr(page, field, None)
                if not current or current in LEGACY_PAGE_VALUES.get(field, set()):
                    setattr(page, field, value)
            page.save()
        line = GeneticLine.objects.filter(brand_name__iexact='Cobb').first()
        if line is None:
            line = GeneticLine.objects.create(**LINE_DEFAULTS)
        else:
            old_demo = line.name == 'Genética Cobb'
            if old_demo:
                line.name = 'Cobb500'
            for field, value in LINE_DEFAULTS.items():
                current = getattr(line, field)
                if field in ('is_featured', 'is_active', 'order') or not current or old_demo:
                    setattr(line, field, value)
            line.save()
        GeneticLine.objects.filter(name='Línea genética de ejemplo', brand_name='Marca por confirmar').update(is_active=False)
        for index, (title, description, icon, link_url) in enumerate(FEATURES, start=1):
            obj, _ = GeneticFeature.objects.get_or_create(genetic_line=line, title=title, defaults={'description': description, 'icon_class': icon, 'link_url': link_url, 'order': index, 'is_active': True})
            if not obj.description:
                obj.description = description
            if not obj.icon_class:
                obj.icon_class = icon
            if not obj.link_url:
                obj.link_url = link_url
            obj.order = index
            obj.is_active = True
            obj.save()
        line.documents.filter(title='Documento de ejemplo – reemplazar').delete()
        assets = Path(settings.BASE_DIR) / 'apps' / 'core' / 'seed_assets' / 'genetica'
        documents = {}
        for index, (title, doc_type, filename) in enumerate(DOCUMENTS, start=1):
            document = line.documents.filter(title=title).first()
            if document is None:
                document = GeneticDocument(genetic_line=line, title=title, document_type=doc_type, order=index, is_active=True)
            document.document_type = doc_type
            document.order = index
            document.is_active = True
            source = assets / filename
            if not document.file and source.exists():
                with source.open('rb') as fh:
                    document.file.save(filename, File(fh), save=False)
            document.save()
            documents[title] = document
        for section_order, (section_title, slug, items) in enumerate(SECTIONS, start=1):
            section, _ = GeneticTechnicalSection.objects.get_or_create(slug=slug, defaults={'title': section_title, 'genetic_line': line, 'order': section_order, 'is_active': True})
            section.title = section_title
            section.genetic_line = line
            section.order = section_order
            section.is_active = True
            section.save()
            for item_order, (label, title, badge, source_name, source_role, description, document_title) in enumerate(items, start=1):
                item = section.items.filter(order=item_order).first()
                if item is None:
                    item = GeneticTechnicalItem(section=section, order=item_order)
                item.label = label
                item.title = title
                item.badge_text = badge
                item.source_name = source_name
                item.source_role = source_role
                item.description = description
                item.document = documents.get(document_title)
                item.order = item_order
                item.is_active = True
                item.save()
        self.stdout.write(self.style.SUCCESS('Genética Cobb500 lista: 7 pestañas técnicas, 28 contenidos, 4 documentos PDF y 6 banners de características.'))
