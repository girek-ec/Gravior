from django.db import migrations, models
from django.db.models import F
from django.core.validators import MinValueValidator, MaxValueValidator


def conservar_fotografia(apps, schema_editor):
    Post = apps.get_model('actualidad', 'Post')
    qs = Post.objects.using(schema_editor.connection.alias)
    qs.filter(main_image='').exclude(thumbnail='').update(main_image=F('thumbnail'))


class Migration(migrations.Migration):
    dependencies = [('actualidad', '0004_seo_paginas_redes')]
    operations = [
        migrations.RunPython(conservar_fotografia),
        migrations.RemoveField(model_name='post', name='thumbnail'),
        migrations.AlterField(model_name='post', name='main_image', field=models.ImageField('fotografía única', upload_to='blog/', blank=True, help_text='Una sola imagen WebP optimizada para tarjeta y artículo. Ajusta ambos encuadres abajo; si está vacía se usa STATIC.')),
        migrations.AddField(model_name='post', name='card_focus_x', field=models.PositiveSmallIntegerField('Tarjeta cuadrada · posición horizontal (%)', default=50, validators=[MinValueValidator(0), MaxValueValidator(100)])),
        migrations.AddField(model_name='post', name='card_focus_y', field=models.PositiveSmallIntegerField('Tarjeta cuadrada · posición vertical (%)', default=50, validators=[MinValueValidator(0), MaxValueValidator(100)])),
        migrations.AddField(model_name='post', name='card_zoom', field=models.PositiveSmallIntegerField('Tarjeta cuadrada · zoom (%)', default=100, validators=[MinValueValidator(100), MaxValueValidator(200)])),
        migrations.AddField(model_name='post', name='detail_focus_x', field=models.PositiveSmallIntegerField('Publicación panorámica · posición horizontal (%)', default=50, validators=[MinValueValidator(0), MaxValueValidator(100)])),
        migrations.AddField(model_name='post', name='detail_focus_y', field=models.PositiveSmallIntegerField('Publicación panorámica · posición vertical (%)', default=50, validators=[MinValueValidator(0), MaxValueValidator(100)])),
        migrations.AddField(model_name='post', name='detail_zoom', field=models.PositiveSmallIntegerField('Publicación panorámica · zoom (%)', default=100, validators=[MinValueValidator(100), MaxValueValidator(200)])),
    ]
