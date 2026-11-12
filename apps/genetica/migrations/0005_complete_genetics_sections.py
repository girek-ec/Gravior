from django.db import migrations, models
import apps.core.validators

class Migration(migrations.Migration):
    dependencies = [
        ('genetica', '0004_schedule_layout_models'),
    ]
    operations = [
        migrations.AddField(
            model_name='geneticspage',
            name='line_section_label',
            field=models.CharField(default='Genética Cobb500', max_length=80, verbose_name='etiqueta sección Cobb500'),
        ),
        migrations.AddField(
            model_name='geneticspage',
            name='line_section_title',
            field=models.CharField(default='Genética de alto valor para una producción eficiente', max_length=180, verbose_name='título sección Cobb500'),
        ),
        migrations.AddField(
            model_name='geneticspage',
            name='line_primary_button_text',
            field=models.CharField(default='Solicitar información', max_length=60, verbose_name='texto botón principal'),
        ),
        migrations.AddField(
            model_name='geneticspage',
            name='line_primary_button_url',
            field=models.CharField(default='/contacto/', max_length=500, validators=[apps.core.validators.validate_link], verbose_name='enlace botón principal'),
        ),
        migrations.AddField(
            model_name='geneticspage',
            name='line_secondary_button_text',
            field=models.CharField(default='Ver documentación', max_length=60, verbose_name='texto botón secundario'),
        ),
        migrations.AddField(
            model_name='geneticspage',
            name='line_secondary_button_url',
            field=models.CharField(default='#genetica-tecnica', max_length=500, validators=[apps.core.validators.validate_link], verbose_name='enlace botón secundario'),
        ),
        migrations.AddField(
            model_name='geneticspage',
            name='line_support_value',
            field=models.CharField(default='Cobb500', max_length=80, verbose_name='valor destacado respaldo'),
        ),
        migrations.AddField(
            model_name='geneticspage',
            name='line_support_text',
            field=models.CharField(default='genética respaldada por documentación y manejo técnico.', max_length=160, verbose_name='texto respaldo'),
        ),
        migrations.AddField(
            model_name='geneticspage',
            name='features_section_title',
            field=models.CharField(default='Características de la genética', max_length=120, verbose_name='título sección características'),
        ),
        migrations.AddField(
            model_name='geneticspage',
            name='features_section_description',
            field=models.CharField(default='Atributos técnicos que acompañan el potencial productivo de Cobb500.', max_length=220, verbose_name='descripción sección características'),
        ),
        migrations.AddField(
            model_name='geneticfeature',
            name='image',
            field=models.ImageField(blank=True, help_text='Opcional. Recomendado: 600 × 672 px. Si se deja vacía se usa la imagen secundaria de la línea genética o el fallback estático.', upload_to='genetics/features/', validators=apps.core.validators.image_validators(5), verbose_name='imagen del banner'),
        ),
        migrations.AddField(
            model_name='geneticfeature',
            name='icon_image',
            field=models.ImageField(blank=True, help_text='Opcional. Recomendado: 108 × 102 px. Si se deja vacío se usa el fallback estático.', upload_to='genetics/features/icons/', validators=apps.core.validators.image_validators(1), verbose_name='icono gráfico'),
        ),
        migrations.AddField(
            model_name='geneticfeature',
            name='link_url',
            field=models.CharField(default='#genetica-tecnica', max_length=500, validators=[apps.core.validators.validate_link], verbose_name='enlace del banner'),
        ),
    ]
