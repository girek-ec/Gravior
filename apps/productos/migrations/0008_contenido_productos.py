from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('productos', '0007_seo_paginas_redes')]
    operations = [
        migrations.AddField(model_name='productcatalogseo', name='page_title', field=models.CharField('Etiqueta de portada (H1)', max_length=100, default='Productos')),
        migrations.AddField(model_name='productcatalogseo', name='hero_heading', field=models.CharField('Título principal de portada (H2)', max_length=220, default='Soluciones avícolas presentadas de forma clara y profesional')),
        migrations.AddField(model_name='productcatalogseo', name='hero_image', field=models.ImageField('Fotografía de portada', upload_to='products/page/', blank=True, help_text='Opcional. WebP optimizado. Vacía: cabecera del producto destacado, imagen principal o respaldo STATIC.')),
        migrations.AddField(model_name='productcatalogseo', name='proposal_heading', field=models.CharField('Título de la propuesta', max_length=160, default='Nuestra propuesta de productos')),
        migrations.AddField(model_name='productcatalogseo', name='proposal_points', field=models.TextField('Puntos de la propuesta', blank=True, max_length=1200, help_text='Hasta seis puntos, uno por línea. Vacío: propuesta automática del producto destacado y textos de respaldo.')),
        migrations.AddField(model_name='productcatalogseo', name='all_categories_label', field=models.CharField('Etiqueta del filtro general', max_length=60, default='Todos')),
        migrations.AddField(model_name='productcatalogseo', name='featured_label', field=models.CharField('Etiqueta de producto destacado', max_length=60, default='Destacado')),
        migrations.AddField(model_name='productcatalogseo', name='inquiry_button_text', field=models.CharField('Texto general del botón de consulta', max_length=40, default='Solicitar información', help_text='Se utiliza cuando el producto no tiene texto propio.')),
        migrations.AlterModelOptions(name='productcatalogseo', options={'verbose_name': 'contenido de Productos', 'verbose_name_plural': 'contenido de Productos'}),
    ]
