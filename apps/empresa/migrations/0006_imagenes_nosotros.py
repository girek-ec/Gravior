"""Centraliza imágenes de Nosotros, sin copiar ni eliminar archivos físicos."""
from django.db import migrations, models
from apps.core.validators import image_validators

def centralizar_vision(apps, schema_editor):
    AboutPage = apps.get_model('empresa', 'AboutPage')
    ContactPage = apps.get_model('contacto', 'ContactPage')
    alias = schema_editor.connection.alias
    about = AboutPage.objects.using(alias).order_by('pk').first()
    contact = ContactPage.objects.using(alias).order_by('pk').first()
    if about is None or contact is None:
        return
    # La antigua plantilla daba prioridad a la foto de Contacto sobre secondary_image.
    values = {}
    if contact.nosotros_vision_image:
        values['secondary_image'] = contact.nosotros_vision_image.name
    if contact.nosotros_vision_decoration_image and not about.vision_decoration_image:
        values['vision_decoration_image'] = contact.nosotros_vision_decoration_image.name
    if values:
        AboutPage.objects.using(alias).filter(pk=about.pk).update(**values)

class Migration(migrations.Migration):
    dependencies = [
        ('empresa', '0005_marcas_grupo_no06'),
        ('contacto', '0008_alter_contactreason_is_active_delete_contactmessage'),
    ]
    operations = [
        migrations.AddField(model_name='aboutpage', name='vision_decoration_image', field=models.ImageField('imagen decorativa de Nuestra visión', upload_to='about/vision/', blank=True, validators=image_validators(3), help_text='Opcional. Si queda vacía no se muestra decoración.')),
        migrations.AddField(model_name='aboutpage', name='purpose_graphic_image', field=models.ImageField('gráfico junto al propósito institucional', upload_to='about/purpose/', blank=True, validators=image_validators(3), help_text='Opcional. Si queda vacío se usa el gráfico STATIC actual.')),
        migrations.AddField(model_name='aboutpage', name='purpose_decoration_image', field=models.ImageField('decoración lateral del propósito institucional', upload_to='about/purpose/', blank=True, validators=image_validators(3), help_text='Opcional. Si queda vacía se usa el isotipo STATIC actual. Se muestra desde pantallas medianas.')),
        migrations.RunPython(centralizar_vision),
    ]
