# CO-02 | Migración de ContactChannel a SiteConfiguration, FUENTE ÚNICA.
# No se duplican números, mensajes, imágenes ni textos en ContactPage.
from django.db import migrations

DEPARTMENTS = ('informacion', 'ventas', 'administracion', 'logistica', 'distribucion')
IMAGES = {
    'informacion': 'whatsapp_general_image',
    'ventas': 'whatsapp_sales_image',
    'administracion': 'whatsapp_administration_image',
    'logistica': 'whatsapp_logistics_image',
    'distribucion': 'whatsapp_distribution_image',
}

def migrar_canales(apps, schema_editor):
    Channel = apps.get_model('contacto', 'ContactChannel')
    Config = apps.get_model('core', 'SiteConfiguration')
    db = schema_editor.connection.alias
    channels = list(Channel.objects.using(db).order_by('order', 'pk').values())
    if not channels:
        return
    config = Config.objects.using(db).order_by('pk').first()
    if config is None:
        raise RuntimeError('No hay SiteConfiguration: se cancela la migración para no perder ContactChannel. Configura primero la empresa.')
    config.contact_legacy_archive = [
        {key: value.isoformat() if hasattr(value, 'isoformat') else value for key, value in row.items()}
        for row in channels
    ]
    update = {'contact_legacy_archive'}
    assigned = set()
    for row in channels:
        key = row.get('department')
        if key not in DEPARTMENTS or key in assigned:
            continue
        assigned.add(key)
        heading = row.get('heading') or row.get('name') or ''
        description = row.get('description') or ''
        if heading:
            setattr(config, f'contact_{key}_heading', heading)
            update.add(f'contact_{key}_heading')
        if description:
            setattr(config, f'contact_{key}_description', description)
            update.add(f'contact_{key}_description')
        setattr(config, f'contact_{key}_enabled', bool(row.get('is_active')))
        update.add(f'contact_{key}_enabled')
        image = row.get('tab_image')
        image_field = IMAGES[key]
        if image and not getattr(config, image_field):
            setattr(config, image_field, image)
            update.add(image_field)
        # Teléfonos, mensajes y correos nunca se copian sobre CG ni CorporateEmail;
        # prevalecen sus datos existentes. El JSON contiene el historial anterior.
    config.save(using=db, update_fields=list(update))

def restaurar_canales(apps, schema_editor):
    Channel = apps.get_model('contacto', 'ContactChannel')
    Config = apps.get_model('core', 'SiteConfiguration')
    db = schema_editor.connection.alias
    config = Config.objects.using(db).order_by('pk').first()
    if not config:
        return
    from datetime import datetime
    for row in config.contact_legacy_archive or []:
        data = dict(row)
        pk = data.pop('id', None)
        if pk is None:
            continue
        for attr in ('created_at', 'updated_at'):
            if isinstance(data.get(attr), str):
                data[attr] = datetime.fromisoformat(data[attr])
        Channel.objects.using(db).update_or_create(pk=pk, defaults=data)

class Migration(migrations.Migration):
    dependencies = [
        ('contacto', '0005_seo_paginas_redes'),
        ('core', '0007_contacto_cgwa_unico'),
    ]
    operations = [
        migrations.RunPython(migrar_canales, restaurar_canales),
        migrations.DeleteModel(name='ContactChannel'),
    ]
