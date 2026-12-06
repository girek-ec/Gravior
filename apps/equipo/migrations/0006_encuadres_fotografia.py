# GRAVIOR | Encuadres independientes sin modificar archivos MEDIA existentes.
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import migrations, models


def preserve_existing_photos(apps, schema_editor):
    Member = apps.get_model('equipo', 'TeamMember')
    Member.objects.using(schema_editor.connection.alias).exclude(contact_photo='').update(contact_use_separate_photo=True)


class Migration(migrations.Migration):
    dependencies = [('equipo', '0005_migrar_departamentos_contacto')]
    operations = [
        migrations.AddField(model_name='teammember', name='contact_use_separate_photo', field=models.BooleanField('usar fotografía horizontal alternativa', default=False)),
        migrations.AddField(model_name='teammember', name='team_focus_x', field=models.PositiveSmallIntegerField('Equipo · posición horizontal (%)', default=50, validators=[MinValueValidator(0), MaxValueValidator(100)])),
        migrations.AddField(model_name='teammember', name='team_focus_y', field=models.PositiveSmallIntegerField('Equipo · posición vertical (%)', default=50, validators=[MinValueValidator(0), MaxValueValidator(100)])),
        migrations.AddField(model_name='teammember', name='team_zoom', field=models.PositiveSmallIntegerField('Equipo · zoom (%)', default=100, validators=[MinValueValidator(100), MaxValueValidator(200)])),
        migrations.AddField(model_name='teammember', name='contact_focus_x', field=models.PositiveSmallIntegerField('Contacto · posición horizontal (%)', default=50, validators=[MinValueValidator(0), MaxValueValidator(100)])),
        migrations.AddField(model_name='teammember', name='contact_focus_y', field=models.PositiveSmallIntegerField('Contacto · posición vertical (%)', default=50, validators=[MinValueValidator(0), MaxValueValidator(100)])),
        migrations.AddField(model_name='teammember', name='contact_zoom', field=models.PositiveSmallIntegerField('Contacto · zoom (%)', default=100, validators=[MinValueValidator(100), MaxValueValidator(200)])),
        migrations.RunPython(preserve_existing_photos, migrations.RunPython.noop),
    ]
