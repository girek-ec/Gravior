"""CO-02 | Control independiente para Llamar y WhatsApp en cada departamento."""
import apps.core.validators
from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [('core', '0007_contacto_cgwa_unico')]
    operations = [
        migrations.AddField(model_name='siteconfiguration', name='contact_informacion_show_whatsapp', field=models.BooleanField('CO-02 · Mostrar botón WhatsApp · Información general', default=True)),
        migrations.AddField(model_name='siteconfiguration', name='contact_informacion_show_phone', field=models.BooleanField('CO-02 · Mostrar botón Llamar · Información general', default=True)),
        migrations.AddField(model_name='siteconfiguration', name='contact_ventas_phone', field=models.CharField('Teléfono para llamadas · Ventas', max_length=30, blank=True, validators=[apps.core.validators.validate_phone], help_text='CO-02 · Llamadas directas de Ventas. Independiente del número WhatsApp.')),
        migrations.AddField(model_name='siteconfiguration', name='contact_ventas_show_whatsapp', field=models.BooleanField('CO-02 · Mostrar botón WhatsApp · Ventas', default=True)),
        migrations.AddField(model_name='siteconfiguration', name='contact_ventas_show_phone', field=models.BooleanField('CO-02 · Mostrar botón Llamar · Ventas', default=True)),
        migrations.AddField(model_name='siteconfiguration', name='contact_administracion_phone', field=models.CharField('Teléfono para llamadas · Administración', max_length=30, blank=True, validators=[apps.core.validators.validate_phone], help_text='CO-02 · Llamadas directas de Administración. Independiente del número WhatsApp.')),
        migrations.AddField(model_name='siteconfiguration', name='contact_administracion_show_whatsapp', field=models.BooleanField('CO-02 · Mostrar botón WhatsApp · Administración', default=True)),
        migrations.AddField(model_name='siteconfiguration', name='contact_administracion_show_phone', field=models.BooleanField('CO-02 · Mostrar botón Llamar · Administración', default=True)),
        migrations.AddField(model_name='siteconfiguration', name='contact_logistica_phone', field=models.CharField('Teléfono para llamadas · Logística', max_length=30, blank=True, validators=[apps.core.validators.validate_phone], help_text='CO-02 · Llamadas directas de Logística. Independiente del número WhatsApp.')),
        migrations.AddField(model_name='siteconfiguration', name='contact_logistica_show_whatsapp', field=models.BooleanField('CO-02 · Mostrar botón WhatsApp · Logística', default=True)),
        migrations.AddField(model_name='siteconfiguration', name='contact_logistica_show_phone', field=models.BooleanField('CO-02 · Mostrar botón Llamar · Logística', default=True)),
        migrations.AddField(model_name='siteconfiguration', name='contact_distribucion_phone', field=models.CharField('Teléfono para llamadas · Distribución', max_length=30, blank=True, validators=[apps.core.validators.validate_phone], help_text='CO-02 · Llamadas directas de Distribución. Independiente del número WhatsApp.')),
        migrations.AddField(model_name='siteconfiguration', name='contact_distribucion_show_whatsapp', field=models.BooleanField('CO-02 · Mostrar botón WhatsApp · Distribución', default=True)),
        migrations.AddField(model_name='siteconfiguration', name='contact_distribucion_show_phone', field=models.BooleanField('CO-02 · Mostrar botón Llamar · Distribución', default=True)),
    ]
