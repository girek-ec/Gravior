# CG-WA | Textos y visibilidad de CO-02 en el MISMO SiteConfiguration.
# ContactChannel queda solo como antecedente histórico hasta migrar contacto.0006.
from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [('core', '0006_ajustar_ayuda_whatsapp_contacto')]
    operations = [
        migrations.AddField(model_name='siteconfiguration', name='contact_informacion_heading', field=models.CharField('CO-02 · Título Información general', max_length=140, blank=True, default='Atención e información general')),
        migrations.AddField(model_name='siteconfiguration', name='contact_informacion_description', field=models.TextField('CO-02 · Descripción Información general', max_length=500, blank=True, default='Estamos disponibles para atender consultas generales y orientar sus solicitudes.')),
        migrations.AddField(model_name='siteconfiguration', name='contact_informacion_enabled', field=models.BooleanField('CO-02 · Mostrar Información general', default=True)),
        migrations.AddField(model_name='siteconfiguration', name='contact_ventas_heading', field=models.CharField('CO-02 · Título Ventas', max_length=140, blank=True, default='Asesoría comercial y productos')),
        migrations.AddField(model_name='siteconfiguration', name='contact_ventas_description', field=models.TextField('CO-02 · Descripción Ventas', max_length=500, blank=True, default='Información sobre productos avícolas, líneas genéticas y disponibilidad.')),
        migrations.AddField(model_name='siteconfiguration', name='contact_ventas_enabled', field=models.BooleanField('CO-02 · Mostrar Ventas', default=True)),
        migrations.AddField(model_name='siteconfiguration', name='contact_administracion_heading', field=models.CharField('CO-02 · Título Administración', max_length=140, blank=True, default='Gestiones administrativas')),
        migrations.AddField(model_name='siteconfiguration', name='contact_administracion_description', field=models.TextField('CO-02 · Descripción Administración', max_length=500, blank=True, default='Consultas relacionadas con pagos, facturación y documentación.')),
        migrations.AddField(model_name='siteconfiguration', name='contact_administracion_enabled', field=models.BooleanField('CO-02 · Mostrar Administración', default=True)),
        migrations.AddField(model_name='siteconfiguration', name='contact_logistica_heading', field=models.CharField('CO-02 · Título Logística', max_length=140, blank=True, default='Coordinación logística')),
        migrations.AddField(model_name='siteconfiguration', name='contact_logistica_description', field=models.TextField('CO-02 · Descripción Logística', max_length=500, blank=True, default='Coordinación de pedidos, transporte y procesos logísticos.')),
        migrations.AddField(model_name='siteconfiguration', name='contact_logistica_enabled', field=models.BooleanField('CO-02 · Mostrar Logística', default=True)),
        migrations.AddField(model_name='siteconfiguration', name='contact_distribucion_heading', field=models.CharField('CO-02 · Título Distribución', max_length=140, blank=True, default='Entregas y distribución')),
        migrations.AddField(model_name='siteconfiguration', name='contact_distribucion_description', field=models.TextField('CO-02 · Descripción Distribución', max_length=500, blank=True, default='Información sobre entregas, rutas y seguimiento de distribución.')),
        migrations.AddField(model_name='siteconfiguration', name='contact_distribucion_enabled', field=models.BooleanField('CO-02 · Mostrar Distribución', default=True)),
        migrations.AddField(model_name='siteconfiguration', name='contact_legacy_archive', field=models.JSONField('Respaldo interno de canales anteriores', default=list, blank=True, editable=False)),
    ]
