from django.db import migrations, models
from django.db.models import F


def preserve_only_photo(apps, schema_editor):
    Member = apps.get_model('equipo', 'TeamMember')
    Member.objects.using(schema_editor.connection.alias).filter(photo='').exclude(contact_photo='').update(photo=F('contact_photo'))
    if schema_editor.connection.vendor == 'postgresql':
        schema_editor.execute('SET CONSTRAINTS ALL IMMEDIATE')


class Migration(migrations.Migration):
    dependencies = [('equipo', '0008_origen_correo_contacto')]
    operations = [
        migrations.AddField(model_name='teammember', name='contact_phone_source', field=models.CharField('origen del teléfono en Contacto', max_length=12, choices=[('auto', 'Automático (responsable: departamento; otros: individual)'), ('department', 'Institucional del departamento'), ('individual', 'Individual del integrante')], default='auto', help_text='Solo se publica el canal seleccionado si está autorizado. Sin respaldo de otro número.')),
        migrations.AddField(model_name='teammember', name='contact_whatsapp_source', field=models.CharField('origen del WhatsApp en Contacto', max_length=12, choices=[('auto', 'Automático (responsable: departamento; otros: individual)'), ('department', 'Institucional del departamento'), ('individual', 'Individual del integrante')], default='auto', help_text='Solo se publica el canal seleccionado si está autorizado. Sin respaldo de otro número.')),
        migrations.RunPython(preserve_only_photo, migrations.RunPython.noop),
        migrations.RemoveField(model_name='teammember', name='contact_use_separate_photo'),
        migrations.RemoveField(model_name='teammember', name='contact_photo'),
    ]
