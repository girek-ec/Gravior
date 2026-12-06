"""Traslada CG-06 a Departamentos sin editar integrantes ni archivos MEDIA."""
from django.db import migrations, models


def transfer_emails(apps, schema_editor):
    Department = apps.get_model('equipo', 'TeamDepartment')
    Email = apps.get_model('core', 'CorporateEmail')
    Config = apps.get_model('core', 'SiteConfiguration')
    db = schema_editor.connection.alias
    departments = Department.objects.using(db)
    emails = Email.objects.using(db)
    represented = set()
    config = Config.objects.using(db).order_by('pk').first()
    if config and config.main_email:
        represented.add(config.main_email.strip().casefold())
    # Copia cada relación existente, incluso si el correo está desactivado.
    for department in departments.exclude(corporate_email_id=None).select_related('corporate_email').iterator():
        old = department.corporate_email
        departments.filter(pk=department.pk).update(email=old.email, show_institutional_email=old.is_active)
        represented.add(old.email.strip().casefold())
    # No asignar arbitrariamente direcciones no vinculadas ni publicarlas.
    # Conserva una dirección por registro pendiente cuando no está ya representada.
    for old in emails.order_by('order', 'pk').iterator():
        key = old.email.strip().casefold()
        if not key or key in represented:
            continue
        base = f'correo-pendiente-{old.pk}'
        slug, suffix = base, 1
        while departments.filter(slug=slug).exists():
            slug = f'{base}-{suffix}'
            suffix += 1
        departments.create(name=f'{old.label} (correo pendiente de asignar)', slug=slug,
            email=old.email, show_institutional_email=False, show_in_contact=False,
            is_active=False, order=old.order)
        represented.add(key)
    if schema_editor.connection.vendor == 'postgresql':
        schema_editor.execute('SET CONSTRAINTS ALL IMMEDIATE')


class Migration(migrations.Migration):
    dependencies = [('equipo', '0006_encuadres_fotografia'), ('core', '0009_siteconfiguration_contact_email_enabled_and_more')]
    operations = [
        migrations.AddField(model_name='teamdepartment', name='email', field=models.EmailField('correo institucional', blank=True, max_length=254, help_text='Correo electrónico propio del departamento.')),
        migrations.AddField(model_name='teamdepartment', name='show_institutional_email', field=models.BooleanField('publicar correo institucional', default=True, help_text='Controla el correo institucional del footer y los canales corporativos; no cambia el permiso de los integrantes en Contacto.')),
        migrations.RunPython(transfer_emails),
        migrations.RemoveField(model_name='teamdepartment', name='corporate_email'),
    ]
