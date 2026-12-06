from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('inicio', '0010_retirar_acordeon_in06')]
    operations = [
        migrations.AddField(
            model_name='homepagecontent', name='show_process_section',
            field=models.BooleanField(default=True, verbose_name='Mostrar sección en Inicio',
                help_text='Desactivar para ocultar IN-07 completo. Requiere al menos una etapa activa.'),
        ),
    ]
