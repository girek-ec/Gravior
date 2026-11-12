from django.db import migrations, models
import apps.core.validators

def create_default_page(apps, schema_editor):
    GeneticsPage = apps.get_model('genetica', 'GeneticsPage')
    if not GeneticsPage.objects.exists():
        GeneticsPage.objects.create(
            page_title='Genética avícola',
            headline='Potencial genético para una producción eficiente',
            primary_button_text='Conoce nuestras soluciones',
            primary_button_url='/contacto/',
            secondary_button_text='Ver servicios técnicos',
            secondary_button_url='/calidad-bioseguridad/',
            seo_title='Genética avícola | GRAVIOR',
            seo_description='Conoce la genética avícola Cobb500 con información técnica de desempeño, nutrición y manejo disponible a través de GRAVIOR.',
        )

def reverse_default_page(apps, schema_editor):
    GeneticsPage = apps.get_model('genetica', 'GeneticsPage')
    GeneticsPage.objects.filter(page_title='Genética avícola', headline='Potencial genético para una producción eficiente').delete()

class Migration(migrations.Migration):
    dependencies = [('genetica', '0001_initial')]
    operations = [
        migrations.CreateModel(
            name='GeneticsPage',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='creado')),
                ('updated_at', models.DateTimeField(auto_now=True, verbose_name='actualizado')),
                ('page_title', models.CharField(default='Genética avícola', max_length=80, verbose_name='título de página')),
                ('headline', models.CharField(default='Potencial genético para una producción eficiente', max_length=180, verbose_name='mensaje principal')),
                ('hero_image', models.ImageField(blank=True, help_text='Puede subir JPG, JPEG, PNG o WebP. Se convierte automáticamente a WebP. Recomendado: 960 × 489 px, máx. 5 MB. Si se deja vacía se muestra la imagen estática de respaldo.', upload_to='genetics/page/', validators=apps.core.validators.image_validators(5), verbose_name='imagen de cabecera')),
                ('primary_button_text', models.CharField(default='Conoce nuestras soluciones', max_length=60, verbose_name='texto del botón principal')),
                ('primary_button_url', models.CharField(default='/contacto/', max_length=500, validators=[apps.core.validators.validate_link], verbose_name='enlace del botón principal')),
                ('secondary_button_text', models.CharField(default='Ver servicios técnicos', max_length=60, verbose_name='texto del botón secundario')),
                ('secondary_button_url', models.CharField(default='/calidad-bioseguridad/', max_length=500, validators=[apps.core.validators.validate_link], verbose_name='enlace del botón secundario')),
                ('seo_title', models.CharField(blank=True, max_length=70, verbose_name='título SEO')),
                ('seo_description', models.TextField(blank=True, max_length=300, verbose_name='descripción SEO')),
            ],
            options={'verbose_name': 'página de genética', 'verbose_name_plural': 'página de genética'},
        ),
        migrations.AlterField(
            model_name='geneticline',
            name='brand_logo',
            field=models.ImageField(blank=True, help_text='Solo logos autorizados por la marca. Puede subir PNG o WebP; se optimiza a WebP. Recomendado: aprox. 197 × 87 px, máx. 1 MB.', upload_to='genetics/brands/', validators=apps.core.validators.image_validators(1), verbose_name='logo de la marca'),
        ),
        migrations.AlterField(
            model_name='geneticline',
            name='main_image',
            field=models.ImageField(blank=True, help_text='Puede subir JPG, JPEG, PNG o WebP. Se convierte automáticamente a WebP. Recomendado: 578 × 691 px, máx. 5 MB. Si se deja vacía se usa la imagen estática de respaldo.', upload_to='genetics/', validators=apps.core.validators.image_validators(5), verbose_name='imagen principal'),
        ),
        migrations.AlterField(
            model_name='geneticline',
            name='secondary_image',
            field=models.ImageField(blank=True, help_text='Una sola imagen de fondo reutilizada en las tarjetas de características. Recomendado: 600 × 672 px. Si se deja vacía se usa la imagen estática de respaldo.', upload_to='genetics/features/', validators=apps.core.validators.image_validators(5), verbose_name='fondo de tarjetas'),
        ),
        migrations.AlterField(
            model_name='geneticline',
            name='summary',
            field=models.TextField(help_text='Se muestra como título sobre las tarjetas de características.', max_length=300, verbose_name='resumen / título de características'),
        ),
        migrations.AlterField(
            model_name='geneticline',
            name='application',
            field=models.TextField(blank=True, help_text='Texto breve que aparece junto al logo de la marca al final del bloque principal.', verbose_name='aplicación / respaldo'),
        ),
        migrations.AlterField(
            model_name='geneticfeature',
            name='description',
            field=models.TextField(help_text='Texto técnico breve respaldado por documentación autorizada.', max_length=300, verbose_name='descripción'),
        ),
        migrations.AlterField(
            model_name='geneticdocument',
            name='title',
            field=models.CharField(max_length=180, verbose_name='título del documento'),
        ),
        migrations.AlterField(
            model_name='geneticdocument',
            name='file',
            field=models.FileField(help_text='PDF técnico autorizado para consulta o distribución. Máx. 10 MB.', upload_to='genetics/documents/', validators=apps.core.validators.pdf_validators(10), verbose_name='archivo PDF'),
        ),
        migrations.RunPython(create_default_page, reverse_default_page),
    ]
