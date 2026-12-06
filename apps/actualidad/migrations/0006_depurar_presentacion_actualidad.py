from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('actualidad', '0005_fotografia_unica_encuadres')]
    operations = [
        migrations.AddField(model_name='newspage', name='documents_heading', field=models.CharField('02 · Título de la biblioteca documental', max_length=160, default='Biblioteca documental')),
        migrations.RemoveField(model_name='newspage', name='decoration_image'),
        migrations.RemoveField(model_name='newspage', name='intro_image'),
        migrations.RemoveField(model_name='newspage', name='intro_eyebrow'),
        migrations.RemoveField(model_name='newspage', name='intro_heading'),
        migrations.RemoveField(model_name='newspage', name='intro_description'),
        migrations.RemoveField(model_name='newspage', name='primary_button_text'),
        migrations.RemoveField(model_name='newspage', name='primary_button_url'),
        migrations.RemoveField(model_name='newspage', name='secondary_button_text'),
        migrations.RemoveField(model_name='newspage', name='secondary_button_url'),
        migrations.RemoveField(model_name='newspage', name='proof_image'),
        migrations.RemoveField(model_name='newspage', name='proof_highlight'),
        migrations.RemoveField(model_name='newspage', name='proof_caption'),
    ]
