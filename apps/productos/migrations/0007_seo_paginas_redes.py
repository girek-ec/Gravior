# GRAVIOR · SEO automático y editable por página. No modifica registros previos.
from django.db import migrations, models
from django.core.validators import MinValueValidator, MaxValueValidator

class Migration(migrations.Migration):
    dependencies = [
        ('productos', '0006_product_genetic_line'),
    ]
    operations = [
        migrations.CreateModel(
            name='ProductCatalogSEO',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='creado')),
                ('updated_at', models.DateTimeField(auto_now=True, verbose_name='actualizado')),
                ('seo_title', models.CharField('SEO · Título personalizado', max_length=170, blank=True, help_text='Vacío: utiliza el título real de la página. Recomendación orientativa: 50–60 caracteres.')),
                ('seo_description', models.TextField('SEO · Descripción personalizada', max_length=500, blank=True, help_text='Vacío: utiliza la descripción o introducción real. Recomendación orientativa: 140–160 caracteres.')),
                ('seo_social_title', models.CharField('Redes · Título personalizado', max_length=180, blank=True, help_text='Vacío: reutiliza el título SEO resuelto.')),
                ('seo_social_description', models.TextField('Redes · Descripción personalizada', max_length=500, blank=True, help_text='Vacío: reutiliza la descripción SEO resuelta.')),
                ('seo_image', models.ImageField('Redes · Imagen personalizada (opcional)', upload_to='seo/social/', blank=True, help_text='JPG, PNG o WebP. Se conserva la original y se produce automáticamente un JPG 1200 × 630 para compartir. Vacío: cabecera MEDIA → cabecera STATIC → respaldo corporativo.')),
                ('seo_focus_x', models.PositiveSmallIntegerField('Imagen · Enfoque horizontal (%)', default=50, validators=[MinValueValidator(0), MaxValueValidator(100)], help_text='0 izquierda · 50 centro · 100 derecha. Se aplica al recorte social.')),
                ('seo_focus_y', models.PositiveSmallIntegerField('Imagen · Enfoque vertical (%)', default=50, validators=[MinValueValidator(0), MaxValueValidator(100)], help_text='0 arriba · 50 centro · 100 abajo. Se aplica al recorte social.')),
                ('seo_noindex', models.BooleanField('SEO · No indexar esta página', default=False, help_text='Si se activa publica noindex,follow. Dejar desactivado para páginas públicas.')),
            ],
            options={'verbose_name':'SEO de la página Productos', 'verbose_name_plural':'SEO de la página Productos'},
        ),
    ]
