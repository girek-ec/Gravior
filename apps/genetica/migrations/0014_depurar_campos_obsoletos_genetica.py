from django.db import migrations, models
from apps.core.validators import validate_link

PAGE_REMOVED = ['intro_icon', 'intro_text', 'intro_highlight', 'intro_image', 'counter_documents_label', 'counter_sections_label', 'cta_badge', 'cta_prefix', 'cta_highlight', 'cta_suffix', 'cta_url', 'line_section_label', 'line_section_title', 'line_primary_button_text', 'line_primary_button_url', 'line_secondary_button_text', 'line_secondary_button_url', 'line_support_value', 'line_support_text', 'features_section_title', 'features_section_description', 'line_decoration_image']
LINE_REMOVED = ['intro_icon', 'secondary_image']
FEATURE_REMOVED = ['icon_class', 'image', 'icon_image']


def line_updates(page, line):
    """Preserva los valores efectivos del HTML previo sin sobrescribir personalizaciones."""
    is_cobb = 'cobb' in ((line.get('name') or '') + ' ' + (line.get('brand_name') or '')).lower()
    name = line.get('name') or ''
    cobb = page if is_cobb else {}
    defaults = {
        'intro_text': cobb.get('intro_text') or 'Información técnica y recomendaciones de manejo para',
        'intro_highlight': cobb.get('intro_highlight') or name,
        'intro_image': cobb.get('intro_image') or '',
        'features_section_title': cobb.get('features_section_title') or f'Características de {name}',
        'features_section_description': cobb.get('features_section_description') or f'Conoce los atributos y recomendaciones de manejo de {name}.',
        'cta_badge': page.get('cta_badge') or 'Soporte técnico',
        'cta_prefix': page.get('cta_prefix') or 'Consulta la documentación técnica y conoce más sobre',
        'cta_highlight': cobb.get('cta_highlight') or name,
        'cta_suffix': page.get('cta_suffix') or 'con el equipo de GRAVIOR.',
        'cta_url': page.get('cta_url') or '/contacto/',
    }
    limits = {'intro_highlight': 80, 'features_section_title': 120, 'features_section_description': 220, 'cta_highlight': 80}
    return {field: value[:limits[field]] if field in limits else value
            for field, value in defaults.items() if not line.get(field) and value}


def consolidar_contenido(apps, schema_editor):
    Page = apps.get_model('genetica', 'GeneticsPage')
    Line = apps.get_model('genetica', 'GeneticLine')
    db = schema_editor.connection.alias
    page = Page.objects.using(db).order_by('pk').values().first() or {}
    for line in Line.objects.using(db).values().iterator():
        changes = line_updates(page, line)
        if changes:
            Line.objects.using(db).filter(pk=line['id']).update(**changes)


class Migration(migrations.Migration):
    dependencies = [('genetica', '0013_retirar_imagen_general_linea')]
    operations = [
        # Irreversible: los valores retirados no se pueden reconstruir inequívocamente.
        migrations.RunPython(consolidar_contenido),
        *[migrations.RemoveField(model_name='geneticspage', name=f) for f in PAGE_REMOVED],
        *[migrations.RemoveField(model_name='geneticline', name=f) for f in LINE_REMOVED],
        *[migrations.RemoveField(model_name='geneticfeature', name=f) for f in FEATURE_REMOVED],
        migrations.AlterField(model_name='geneticline', name='summary', field=models.TextField('resumen de la línea', max_length=300, help_text='Se muestra debajo del nombre de la línea en GE-02 y como título de solución en IN-05.')),
        migrations.AlterField(model_name='geneticline', name='intro_text', field=models.CharField('GE-02 · Texto introductorio', max_length=140, blank=True, help_text='Texto que aparece antes del destacado. Si se deja vacío se utiliza un texto neutral.')),
        migrations.AlterField(model_name='geneticline', name='intro_highlight', field=models.CharField('GE-02 · Texto destacado', max_length=80, blank=True, help_text='Ej.: Cobb500 o Ross 308. Si está vacío se utiliza el nombre de la línea.')),
        migrations.AlterField(model_name='geneticline', name='application', field=models.TextField('aplicación / respaldo', blank=True, help_text='Texto de la solución genética en Inicio (IN-05), salvo que exista un texto personalizado.')),
        migrations.AlterField(model_name='geneticfeature', name='link_url', field=models.CharField('enlace de la tarjeta', max_length=500, default='#genetica-tecnica', validators=[validate_link])),
    ]
