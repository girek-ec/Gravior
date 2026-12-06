from django.db import migrations


def conservar_fotos_inicio(apps, schema_editor):
    Line = apps.get_model('genetica', 'GeneticLine')
    Tab = apps.get_model('inicio', 'HomeSolutionTab')
    db = schema_editor.connection.alias
    # Conservar exactamente la imagen que se mostraba en IN-05, sin copiar archivos.
    # No sustituir fotos personalizadas ni modificar GE-02.
    for line in Line.objects.using(db).exclude(main_image='').exclude(main_image__isnull=True).iterator():
        Tab.objects.using(db).filter(genetic_line_id=line.pk, image_override='').update(
            image_override=line.main_image.name)


class Migration(migrations.Migration):
    dependencies = [
        ('genetica', '0012_seo_paginas_redes'),
        ('inicio', '0011_publicacion_proceso_in07'),
    ]
    operations = [
        # No se puede reconstruir de forma inequívoca el contenido de la columna retirada.
        migrations.RunPython(conservar_fotos_inicio),
        migrations.RemoveField(model_name='geneticline', name='main_image'),
    ]
