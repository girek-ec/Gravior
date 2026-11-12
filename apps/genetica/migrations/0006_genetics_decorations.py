# GRAVIOR_FASE7_GENETICA: nuevas decoraciones opcionales GE-03 y GE-04.
from django.db import migrations, models
import apps.core.validators

class Migration(migrations.Migration):
    dependencies = [('genetica', '0005_complete_genetics_sections')]
    operations = [
        migrations.AddField(
            model_name='geneticspage', name='technical_decoration_image',
            field=models.ImageField(
                blank=True, upload_to='genetics/page/decor/',
                validators=apps.core.validators.image_validators(2),
                verbose_name='GE-03 · Imagen decorativa de las pestañas técnicas',
                help_text='Opcional. Si se deja vacía, se utiliza genetics-decoration.webp de Crafto. JPG/PNG/WebP, máx. 2 MB.'),
        ),
        migrations.AddField(
            model_name='geneticspage', name='line_decoration_image',
            field=models.ImageField(
                blank=True, upload_to='genetics/page/decor/',
                validators=apps.core.validators.image_validators(2),
                verbose_name='GE-04 · Imagen decorativa de la línea destacada',
                help_text='Opcional. Si se deja vacía, se utiliza genetics-decoration.webp de Crafto. JPG/PNG/WebP, máx. 2 MB.'),
        ),
    ]
