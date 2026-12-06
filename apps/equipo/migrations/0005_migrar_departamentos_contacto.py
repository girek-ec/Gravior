# GRAVIOR | Traslado conservador de CO-02. No elimina datos históricos ni archivos MEDIA.
from django.db import migrations

DEPARTMENTS = (
    ('informacion', 'Información general', 'general', ('info', 'información', 'informacion', 'general')),
    ('ventas', 'Ventas', 'sales', ('ventas', 'comercial')),
    ('administracion', 'Administración', 'administration', ('administracion', 'administración')),
    ('logistica', 'Logística', 'logistics', ('logistica', 'logística')),
    ('distribucion', 'Distribución', 'distribution', ('distribucion', 'distribución')),
)


def forwards(apps, schema_editor):
    Config = apps.get_model('core', 'SiteConfiguration')
    Email = apps.get_model('core', 'CorporateEmail')
    Department = apps.get_model('equipo', 'TeamDepartment')
    db = schema_editor.connection.alias
    config = Config.objects.using(db).order_by('pk').first()
    if config is None:
        return
    emails = list(Email.objects.using(db).filter(is_active=True).order_by('order', 'pk'))
    for order, (key, label, suffix, aliases) in enumerate(DEPARTMENTS):
        email = next((item for item in emails if (item.email_type or '').strip().casefold() in aliases or any(alias in (item.label or '').strip().casefold() for alias in aliases)), None)
        image = getattr(config, f'whatsapp_{suffix}_image', None)
        # Información general sigue usando los datos globales, sin duplicarlos.
        general = key == 'informacion'
        Department.objects.using(db).get_or_create(slug=key, defaults={
            'name': label, 'heading': getattr(config, f'contact_{key}_heading', '') or label,
            'description': getattr(config, f'contact_{key}_description', ''),
            'photo': image.name if image else '', 'corporate_email_id': email.pk if email else None,
            'phone': '' if general else getattr(config, f'contact_{key}_phone', ''),
            'whatsapp': '' if general else getattr(config, f'whatsapp_{suffix}_number', ''),
            'whatsapp_message': '' if general else getattr(config, f'whatsapp_{suffix}_message', ''),
            'show_phone': getattr(config, f'contact_{key}_show_phone', True),
            'show_whatsapp': getattr(config, f'contact_{key}_show_whatsapp', True),
            'show_in_contact': getattr(config, f'contact_{key}_enabled', True),
            'order': order, 'is_active': True,
        })


class Migration(migrations.Migration):
    dependencies = [('equipo', '0004_departamentos_contacto'), ('core', '0009_siteconfiguration_contact_email_enabled_and_more'), ('contacto', '0008_alter_contactreason_is_active_delete_contactmessage')]
    operations = [migrations.RunPython(forwards)]
