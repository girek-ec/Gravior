from django.db import migrations, models
import apps.core.validators


def create_home_content(apps, schema_editor):
    HomePageContent = apps.get_model('inicio', 'HomePageContent')
    HomePageContent.objects.using(schema_editor.connection.alias).get_or_create(pk=1)


class Migration(migrations.Migration):
    dependencies = [('inicio', '0003_simplify_hero_slide_images')]
    operations = [
        migrations.CreateModel(
            name='HomePageContent',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='creado')),
                ('updated_at', models.DateTimeField(auto_now=True, verbose_name='actualizado')),
                ('marquee_message_1', models.CharField(default='Genética avícola de alto valor', max_length=110, verbose_name='IN-02 · Mensaje 1')),
                ('marquee_message_2', models.CharField(default='Calidad y bioseguridad', max_length=110, verbose_name='IN-02 · Mensaje 2')),
                ('marquee_message_3', models.CharField(default='Confianza y respaldo técnico', max_length=110, verbose_name='IN-02 · Mensaje 3')),
                ('about_detail_image', models.ImageField(blank=True, help_text='Opcional. Si está vacía, se utiliza el archivo actual static/crafto/gravior/home/pollo.webp. JPG, PNG o WebP; máximo 3 MB.', upload_to='home/about/', validators=apps.core.validators.image_validators(3), verbose_name='IN-03 · Imagen secundaria')),
                ('why_heading', models.CharField(default='Soluciones integrales para una producción más eficiente', max_length=170, verbose_name='IN-04 · Título principal')),
                ('why_support_image', models.ImageField(blank=True, help_text='Opcional. Si está vacía, se utiliza static/crafto/gravior/home/respaldo-tecnico.png. JPG, PNG o WebP; máximo 3 MB.', upload_to='home/why/', validators=apps.core.validators.image_validators(3), verbose_name='IN-04 · Fotografía de respaldo')),
                ('why_support_before', models.CharField(default='Respaldo técnico de', max_length=100, verbose_name='IN-04 · Frase de respaldo')),
                ('why_support_emphasis', models.CharField(default='especialistas.', max_length=90, verbose_name='IN-04 · Texto destacado subrayado')),
            ],
            options={
                'verbose_name': 'contenido especial de Inicio (IN-02 a IN-04)',
                'verbose_name_plural': 'contenido especial de Inicio (IN-02 a IN-04)',
            },
        ),
        migrations.RunPython(create_home_content, migrations.RunPython.noop),
    ]
