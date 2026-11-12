from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [
        ('genetica', '0002_align_genetics_page_with_template'),
    ]
    operations = [
        migrations.AlterModelOptions(
            name='geneticdocument',
            options={
                'ordering': ['order', 'pk'],
                'verbose_name': 'documento técnico',
                'verbose_name_plural': 'documentos técnicos',
            },
        ),
        migrations.AlterModelOptions(
            name='geneticfeature',
            options={
                'ordering': ['order', 'pk'],
                'verbose_name': 'característica genética',
                'verbose_name_plural': 'características genéticas',
            },
        ),
        migrations.AlterField(
            model_name='geneticfeature',
            name='title',
            field=models.CharField(
                help_text='Ej.: Eficiencia productiva, Uniformidad, Robustez.',
                max_length=80,
                verbose_name='título',
            ),
        ),
    ]
