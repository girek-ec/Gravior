from django.db import migrations, models
import apps.core.validators


class Migration(migrations.Migration):
    dependencies = [('inicio', '0005_home_sections_05_06')]

    operations = [
        migrations.AlterModelOptions(name='homepagecontent', options={
            'verbose_name': 'contenido especial de Inicio (IN-02 a IN-09)',
            'verbose_name_plural': 'contenido especial de Inicio (IN-02 a IN-09)',
        }),
        migrations.AddField(model_name='homepagecontent', name='team_label',
            field=models.CharField(default='Equipo técnico', max_length=90, verbose_name='IN-08 · Etiqueta de equipo')),
        migrations.AddField(model_name='homepagecontent', name='team_heading',
            field=models.CharField(default='Especialistas que acompañan cada etapa', max_length=180, verbose_name='IN-08 · Título del equipo')),
        migrations.AddField(model_name='homepagecontent', name='team_decoration_image',
            field=models.ImageField(blank=True, upload_to='home/team/', validators=apps.core.validators.image_validators(2),
                verbose_name='IN-08 · Imagen decorativa opcional', help_text='Dejar vacío para no mostrar decoración. No se usa la imagen de gimnasio de Crafto.')),
        migrations.AddField(model_name='homepagecontent', name='team_marquee_1',
            field=models.CharField(default='Genética que impulsa el futuro avícola.', max_length=140, verbose_name='IN-08 · Lema animado 1')),
        migrations.AddField(model_name='homepagecontent', name='team_marquee_2',
            field=models.CharField(default='Calidad y bioseguridad para producir con confianza.', max_length=140, verbose_name='IN-08 · Lema animado 2')),
        migrations.AddField(model_name='homepagecontent', name='team_marquee_3',
            field=models.CharField(default='Conocimiento técnico al servicio del productor.', max_length=140, verbose_name='IN-08 · Lema animado 3')),
        migrations.AddField(model_name='homepagecontent', name='show_testimonials',
            field=models.BooleanField(default=False, verbose_name='IN-09 · Publicar sección de testimonios',
                help_text='Solo será visible si existen testimonios activos con autorización verificada.')),
        migrations.AddField(model_name='homepagecontent', name='testimonials_label',
            field=models.CharField(default='Experiencias y confianza', max_length=100, verbose_name='IN-09 · Etiqueta')),
        migrations.AddField(model_name='homepagecontent', name='testimonials_heading',
            field=models.CharField(default='Relaciones construidas con el sector avícola', max_length=180, verbose_name='IN-09 · Título')),
        migrations.AddField(model_name='homepagecontent', name='testimonials_summary',
            field=models.CharField(blank=True, help_text='Se muestra solamente cuando hay testimonios publicados.', max_length=230, verbose_name='IN-09 · Frase inferior (opcional)')),
        migrations.CreateModel(name='HomeTestimonial', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='creado')),
            ('updated_at', models.DateTimeField(auto_now=True, verbose_name='actualizado')),
            ('person_name', models.CharField(max_length=130, verbose_name='Nombre de la persona o empresa')),
            ('role', models.CharField(blank=True, max_length=110, verbose_name='Cargo o relación comercial (opcional)')),
            ('company', models.CharField(blank=True, max_length=130, verbose_name='Empresa (opcional)')),
            ('quote', models.TextField(max_length=650, verbose_name='Testimonio aprobado')),
            ('photo', models.ImageField(blank=True, upload_to='home/testimonials/', validators=apps.core.validators.image_validators(2),
                verbose_name='Fotografía autorizada (opcional)', help_text='Solo si existe autorización para publicar la imagen; JPG/PNG/WebP máx. 2 MB.')),
            ('publication_authorized', models.BooleanField(default=False, verbose_name='Autorización de publicación verificada',
                help_text='Marcar exclusivamente después de comprobar la autorización del titular.')),
            ('is_active', models.BooleanField(default=False, verbose_name='Mostrar en Inicio')),
            ('order', models.PositiveIntegerField(default=0, verbose_name='Orden')),
        ], options={'ordering': ('order', 'pk'), 'verbose_name': 'IN-09 · Testimonio autorizado',
                    'verbose_name_plural': 'IN-09 · Testimonios autorizados'}),
    ]
