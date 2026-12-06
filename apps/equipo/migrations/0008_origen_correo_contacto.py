from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('equipo', '0007_correo_institucional_directo')]
    operations = [
        migrations.AddField(model_name='teammember', name='contact_email_source', field=models.CharField('origen del correo en Contacto', max_length=12, choices=[('auto', 'Automático (responsable: departamento; otros: individual)'), ('department', 'Correo institucional del departamento'), ('individual', 'Correo individual del integrante')], default='auto', help_text='Solo se publica el correo seleccionado si está autorizado. No se sustituye por otro correo si falta o está oculto.')),
    ]
