# CO-02 | Help text sin referencia al modelo ContactChannel retirado.
from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [('core', '0005_siteconfiguration_whatsapp_administration_image_and_more')]
    operations = [
        migrations.AlterField(model_name='siteconfiguration', name='whatsapp_general_image', field=models.ImageField('Imagen de WhatsApp · Información general', upload_to='site/whatsapp/', blank=True, help_text='CO-02 · Contacto. Si queda vacía, utiliza el respaldo STATIC gravior/contact/contacto.webp.')),
        migrations.AlterField(model_name='siteconfiguration', name='whatsapp_sales_image', field=models.ImageField('Imagen de WhatsApp · Ventas', upload_to='site/whatsapp/', blank=True, help_text='CO-02 · Contacto. Si queda vacía, utiliza el respaldo STATIC gravior/contact/contacto.webp.')),
        migrations.AlterField(model_name='siteconfiguration', name='whatsapp_administration_image', field=models.ImageField('Imagen de WhatsApp · Administración', upload_to='site/whatsapp/', blank=True, help_text='CO-02 · Contacto. Si queda vacía, utiliza el respaldo STATIC gravior/contact/contacto.webp.')),
        migrations.AlterField(model_name='siteconfiguration', name='whatsapp_logistics_image', field=models.ImageField('Imagen de WhatsApp · Logística', upload_to='site/whatsapp/', blank=True, help_text='CO-02 · Contacto. Si queda vacía, utiliza el respaldo STATIC gravior/contact/contacto.webp.')),
        migrations.AlterField(model_name='siteconfiguration', name='whatsapp_distribution_image', field=models.ImageField('Imagen de WhatsApp · Distribución', upload_to='site/whatsapp/', blank=True, help_text='CO-02 · Contacto. Si queda vacía, utiliza el respaldo STATIC gravior/contact/contacto.webp.')),
    ]
