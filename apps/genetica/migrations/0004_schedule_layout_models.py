from django.db import migrations, models
import django.db.models.deletion
import apps.core.validators

class Migration(migrations.Migration):
    dependencies = [
        ('genetica', '0003_alter_geneticdocument_options_and_more'),
    ]
    operations = [
        migrations.RemoveField(model_name='geneticspage', name='primary_button_text'),
        migrations.RemoveField(model_name='geneticspage', name='primary_button_url'),
        migrations.RemoveField(model_name='geneticspage', name='secondary_button_text'),
        migrations.RemoveField(model_name='geneticspage', name='secondary_button_url'),
        migrations.AddField(
            model_name='geneticspage',
            name='intro_icon',
            field=models.ImageField(blank=True, help_text='Opcional. Recomendado: 48 × 34 px. Si se deja vacío se usa el recurso estático de respaldo.', upload_to='genetics/page/', validators=apps.core.validators.image_validators(1), verbose_name='icono del bloque introductorio'),
        ),
        migrations.AddField(
            model_name='geneticspage',
            name='intro_text',
            field=models.CharField(default='Genética respaldada por información técnica para acompañar decisiones de', max_length=140, verbose_name='texto introductorio'),
        ),
        migrations.AddField(
            model_name='geneticspage',
            name='intro_highlight',
            field=models.CharField(default='producción avícola.', max_length=80, verbose_name='texto destacado introductorio'),
        ),
        migrations.AddField(
            model_name='geneticspage',
            name='intro_image',
            field=models.ImageField(blank=True, help_text='Puede subir JPG, JPEG, PNG o WebP. Se convierte automáticamente a WebP. Recomendado: 784 × 517 px, máx. 5 MB. Si se deja vacía se usa la imagen estática de respaldo.', upload_to='genetics/page/', validators=apps.core.validators.image_validators(5), verbose_name='imagen introductoria'),
        ),
        migrations.AddField(
            model_name='geneticspage',
            name='counter_documents_label',
            field=models.CharField(default='Documentos técnicos', max_length=80, verbose_name='etiqueta contador de documentos'),
        ),
        migrations.AddField(
            model_name='geneticspage',
            name='counter_sections_label',
            field=models.CharField(default='Áreas técnicas', max_length=80, verbose_name='etiqueta contador de áreas'),
        ),
        migrations.AddField(
            model_name='geneticspage',
            name='cta_badge',
            field=models.CharField(default='Soporte técnico', max_length=40, verbose_name='etiqueta del CTA final'),
        ),
        migrations.AddField(
            model_name='geneticspage',
            name='cta_prefix',
            field=models.CharField(default='Consulta la documentación técnica y conoce más sobre', max_length=160, verbose_name='texto inicial del CTA'),
        ),
        migrations.AddField(
            model_name='geneticspage',
            name='cta_highlight',
            field=models.CharField(default='Cobb500', max_length=80, verbose_name='texto destacado del CTA'),
        ),
        migrations.AddField(
            model_name='geneticspage',
            name='cta_suffix',
            field=models.CharField(default='con el equipo de GRAVIOR.', max_length=160, verbose_name='texto final del CTA'),
        ),
        migrations.AddField(
            model_name='geneticspage',
            name='cta_url',
            field=models.CharField(default='/contacto/', max_length=500, validators=[apps.core.validators.validate_link], verbose_name='enlace del CTA'),
        ),
        migrations.CreateModel(
            name='GeneticTechnicalSection',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='creado')),
                ('updated_at', models.DateTimeField(auto_now=True, verbose_name='actualizado')),
                ('title', models.CharField(max_length=50, verbose_name='nombre de la pestaña')),
                ('slug', models.SlugField(blank=True, max_length=70, unique=True, verbose_name='identificador')),
                ('order', models.PositiveIntegerField(default=0, verbose_name='orden')),
                ('is_active', models.BooleanField(default=True, verbose_name='activo')),
                ('genetic_line', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='technical_sections', to='genetica.geneticline', verbose_name='línea genética')),
            ],
            options={'verbose_name': 'pestaña técnica', 'verbose_name_plural': 'pestañas técnicas', 'ordering': ['order', 'pk']},
        ),
        migrations.CreateModel(
            name='GeneticTechnicalItem',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='creado')),
                ('updated_at', models.DateTimeField(auto_now=True, verbose_name='actualizado')),
                ('label', models.CharField(help_text='Texto que ocupa el espacio donde la plantilla original mostraba el horario.', max_length=40, verbose_name='etiqueta lateral')),
                ('title', models.CharField(max_length=140, verbose_name='título')),
                ('badge_text', models.CharField(default='COBB', max_length=30, verbose_name='etiqueta superior de la ficha')),
                ('source_name', models.CharField(default='Cobb', max_length=120, verbose_name='fuente / nombre')),
                ('source_role', models.CharField(default='Información técnica', max_length=100, verbose_name='tipo de contenido')),
                ('image', models.ImageField(blank=True, help_text='Opcional. Recomendado: 210 × 210 px. Si se deja vacía se usa una imagen estática de respaldo.', upload_to='genetics/topics/', validators=apps.core.validators.image_validators(2), verbose_name='imagen de la ficha')),
                ('description', models.TextField(max_length=900, verbose_name='descripción')),
                ('order', models.PositiveIntegerField(default=0, verbose_name='orden')),
                ('is_active', models.BooleanField(default=True, verbose_name='activo')),
                ('document', models.ForeignKey(blank=True, help_text='Opcional. Si se selecciona, la ficha permite abrir el PDF asociado.', null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='technical_items', to='genetica.geneticdocument', verbose_name='documento relacionado')),
                ('section', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='items', to='genetica.genetictechnicalsection', verbose_name='pestaña técnica')),
            ],
            options={'verbose_name': 'contenido técnico', 'verbose_name_plural': 'contenidos técnicos', 'ordering': ['order', 'pk']},
        ),
    ]
