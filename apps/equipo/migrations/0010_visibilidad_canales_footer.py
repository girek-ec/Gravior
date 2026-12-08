from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('equipo', '0009_foto_unica_origen_canales')]
    operations = [
        migrations.AddField(model_name='teamdepartment', name='footer_show_email', field=models.BooleanField('Footer · Correo', default=True, help_text='Mostrar este correo en el pie de página. Requiere también Publicar correo institucional.')),
        migrations.AddField(model_name='teamdepartment', name='footer_show_phone', field=models.BooleanField('Footer · Teléfono', default=False, help_text='Mostrar el teléfono institucional con enlace de llamada en el pie de página.')),
        migrations.AddField(model_name='teamdepartment', name='footer_show_whatsapp', field=models.BooleanField('Footer · WhatsApp', default=False, help_text='Mostrar el WhatsApp institucional en el pie de página. Requiere WhatsApp global activo y número con código de país.')),
        migrations.AlterField(model_name='teamdepartment', name='show_institutional_email', field=models.BooleanField('publicar correo institucional', default=True, help_text='Autoriza el correo institucional en los canales corporativos y en Contacto según sus permisos. El footer tiene además su propio interruptor.')),
    ]
