# GRAVIOR · SEO automático y editable por página. No modifica registros previos.
from django.db import migrations, models
from django.core.validators import MinValueValidator, MaxValueValidator

class Migration(migrations.Migration):
    dependencies = [
        ('actualidad', '0003_pdfdocument'),
    ]
    operations = [
        migrations.AddField(model_name='newspage', name='seo_title', field=models.CharField('SEO · Título personalizado', max_length=170, blank=True, help_text='Vacío: utiliza el título real de la página. Recomendación orientativa: 50–60 caracteres.')),
        migrations.AddField(model_name='newspage', name='seo_description', field=models.TextField('SEO · Descripción personalizada', max_length=500, blank=True, help_text='Vacío: utiliza la descripción o introducción real. Recomendación orientativa: 140–160 caracteres.')),
        migrations.AddField(model_name='newspage', name='seo_social_title', field=models.CharField('Redes · Título personalizado', max_length=180, blank=True, help_text='Vacío: reutiliza el título SEO resuelto.')),
        migrations.AddField(model_name='newspage', name='seo_social_description', field=models.TextField('Redes · Descripción personalizada', max_length=500, blank=True, help_text='Vacío: reutiliza la descripción SEO resuelta.')),
        migrations.AddField(model_name='newspage', name='seo_image', field=models.ImageField('Redes · Imagen personalizada (opcional)', upload_to='seo/social/', blank=True, help_text='JPG, PNG o WebP. Se conserva la original y se produce automáticamente un JPG 1200 × 630 para compartir. Vacío: cabecera MEDIA → cabecera STATIC → respaldo corporativo.')),
        migrations.AddField(model_name='newspage', name='seo_focus_x', field=models.PositiveSmallIntegerField('Imagen · Enfoque horizontal (%)', default=50, validators=[MinValueValidator(0), MaxValueValidator(100)], help_text='0 izquierda · 50 centro · 100 derecha. Se aplica al recorte social.')),
        migrations.AddField(model_name='newspage', name='seo_focus_y', field=models.PositiveSmallIntegerField('Imagen · Enfoque vertical (%)', default=50, validators=[MinValueValidator(0), MaxValueValidator(100)], help_text='0 arriba · 50 centro · 100 abajo. Se aplica al recorte social.')),
        migrations.AddField(model_name='newspage', name='seo_noindex', field=models.BooleanField('SEO · No indexar esta página', default=False, help_text='Si se activa publica noindex,follow. Dejar desactivado para páginas públicas.')),
        migrations.AddField(model_name='post', name='seo_social_title', field=models.CharField('Redes · Título personalizado', max_length=180, blank=True, help_text='Vacío: reutiliza el título SEO resuelto.')),
        migrations.AddField(model_name='post', name='seo_social_description', field=models.TextField('Redes · Descripción personalizada', max_length=500, blank=True, help_text='Vacío: reutiliza la descripción SEO resuelta.')),
        migrations.AddField(model_name='post', name='seo_image', field=models.ImageField('Redes · Imagen personalizada (opcional)', upload_to='seo/social/', blank=True, help_text='JPG, PNG o WebP. Se conserva la original y se produce automáticamente un JPG 1200 × 630 para compartir. Vacío: cabecera MEDIA → cabecera STATIC → respaldo corporativo.')),
        migrations.AddField(model_name='post', name='seo_focus_x', field=models.PositiveSmallIntegerField('Imagen · Enfoque horizontal (%)', default=50, validators=[MinValueValidator(0), MaxValueValidator(100)], help_text='0 izquierda · 50 centro · 100 derecha. Se aplica al recorte social.')),
        migrations.AddField(model_name='post', name='seo_focus_y', field=models.PositiveSmallIntegerField('Imagen · Enfoque vertical (%)', default=50, validators=[MinValueValidator(0), MaxValueValidator(100)], help_text='0 arriba · 50 centro · 100 abajo. Se aplica al recorte social.')),
        migrations.AddField(model_name='post', name='seo_noindex', field=models.BooleanField('SEO · No indexar esta página', default=False, help_text='Si se activa publica noindex,follow. Dejar desactivado para páginas públicas.')),
    ]
