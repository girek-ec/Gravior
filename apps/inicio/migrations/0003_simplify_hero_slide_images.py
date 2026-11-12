import apps.core.validators
from django.db import migrations, models
def delete_legacy_hero_images(apps, schema_editor):
    HeroSlide = apps.get_model('inicio', 'HeroSlide')
    slides = list(HeroSlide.objects.all())
    protected_names = {slide.desktop_image.name for slide in slides if slide.desktop_image and slide.desktop_image.name}
    legacy_files = {}
    for slide in slides:
        for field_name in ('mobile_image', 'thumbnail'):
            file = getattr(slide, field_name, None)
            name = getattr(file, 'name', '') if file else ''
            if name and name not in protected_names:
                legacy_files[name] = file.storage
    for name, storage in legacy_files.items():
        try:
            if storage.exists(name):
                storage.delete(name)
        except Exception:
            pass
class Migration(migrations.Migration):
    dependencies = [('inicio', '0002_hero_mobile_image_help')]
    operations = [
        migrations.RunPython(delete_legacy_hero_images, migrations.RunPython.noop),
        migrations.RemoveField(model_name='heroslide', name='mobile_image'),
        migrations.RemoveField(model_name='heroslide', name='thumbnail'),
        migrations.AlterField(model_name='heroslide', name='desktop_image', field=models.ImageField(help_text='Única imagen del slide para escritorio, tablet, móvil y vista previa del botón Siguiente. Puede subir JPG, JPEG, PNG o WebP; se convierte automáticamente a WebP y se optimiza. Recomendado: 1920 × 1100 px, máx. 5 MB.', upload_to='hero/', validators=apps.core.validators.image_validators(5), verbose_name='imagen del slide')),
    ]
