# GRAVIOR | Departamentos dinámicos y visibilidad de Equipo.
import apps.core.validators
import apps.core.models
import apps.equipo.image_processing
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('equipo', '0003_seo_paginas_redes'), ('core', '0009_siteconfiguration_contact_email_enabled_and_more')]
    operations = [
        migrations.CreateModel(
            name='TeamDepartment',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='creado')),
                ('updated_at', models.DateTimeField(auto_now=True, verbose_name='actualizado')),
                ('name', models.CharField('nombre del departamento', max_length=120)),
                ('slug', models.SlugField('identificador', max_length=140, unique=True, blank=True, help_text='Mantener ventas e informacion para los enlaces corporativos existentes.')),
                ('heading', models.CharField('título para Contacto', max_length=140, blank=True)),
                ('description', models.TextField('descripción para Contacto', max_length=500, blank=True)),
                ('photo', models.ImageField('fotografía horizontal del departamento', upload_to='team/departments/', blank=True)),
                ('corporate_email', models.ForeignKey('core.corporateemail', verbose_name='correo institucional del departamento', on_delete=models.SET_NULL, null=True, blank=True, related_name='team_departments')),
                ('phone', models.CharField('teléfono institucional', max_length=30, blank=True, validators=[apps.core.validators.validate_phone], help_text='Opcional. No se usa el teléfono de otro departamento.')),
                ('whatsapp', models.CharField('WhatsApp institucional', max_length=30, blank=True, validators=[apps.core.validators.validate_phone], help_text='Con código de país. Opcional.')),
                ('whatsapp_message', models.CharField('mensaje inicial de WhatsApp', max_length=500, blank=True, help_text='Variables disponibles: {departamento}, {seccion}, {producto}, {linea}, {referencia}.')),
                ('show_email', models.BooleanField('mostrar correo', default=True)),
                ('show_phone', models.BooleanField('mostrar teléfono y botón Llamar', default=True)),
                ('show_whatsapp', models.BooleanField('mostrar WhatsApp y botón en Contacto', default=True)),
                ('show_in_contact', models.BooleanField('mostrar departamento en Contacto', default=True)),
                ('order', models.PositiveIntegerField('orden', default=0)),
                ('is_active', models.BooleanField('activo', default=True)),
            ],
            options={'verbose_name': 'departamento', 'verbose_name_plural': 'departamentos', 'ordering': ['order', 'pk']},
            bases=(apps.equipo.image_processing.TeamImageMixin, apps.core.models.SlugFromNameMixin, models.Model),
        ),
        migrations.AddField(model_name='teammember', name='department', field=models.ForeignKey('equipo.teamdepartment', verbose_name='departamento', on_delete=models.SET_NULL, null=True, blank=True, related_name='members')),
        migrations.AddField(model_name='teammember', name='contact_photo', field=models.ImageField('fotografía horizontal para Contacto', upload_to='team/contact/', blank=True, help_text='Opcional. Solo fotos autorizadas.')),
        migrations.AddField(model_name='teammember', name='whatsapp', field=models.CharField('WhatsApp', max_length=30, blank=True, validators=[apps.core.validators.validate_phone], help_text='Con código de país. Solo si se autoriza su publicación.')),
        migrations.AddField(model_name='teammember', name='show_in_team', field=models.BooleanField('mostrar en Equipo', default=True)),
        migrations.AddField(model_name='teammember', name='show_in_contact', field=models.BooleanField('habilitar como responsable de Contacto', default=False, help_text='Autoriza mostrar la información de contacto del integrante seleccionado como responsable de su departamento.')),
        migrations.AddField(model_name='teammember', name='contact_show_email', field=models.BooleanField('mostrar correo en Contacto', default=True)),
        migrations.AddField(model_name='teammember', name='contact_show_phone', field=models.BooleanField('mostrar teléfono en Contacto', default=True)),
        migrations.AddField(model_name='teammember', name='contact_show_whatsapp', field=models.BooleanField('mostrar WhatsApp en Contacto', default=True)),
        migrations.AddField(model_name='teamdepartment', name='responsible', field=models.ForeignKey('equipo.teammember', verbose_name='responsable principal', on_delete=models.SET_NULL, null=True, blank=True, related_name='responsible_departments', help_text='Opcional. Debe pertenecer a este departamento y estar habilitado para Contacto.')),
    ]
