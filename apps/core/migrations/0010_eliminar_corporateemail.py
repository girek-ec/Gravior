"""Elimina el modelo anterior solo después de transferir sus direcciones."""
from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [('core', '0009_siteconfiguration_contact_email_enabled_and_more'), ('equipo', '0007_correo_institucional_directo')]
    operations = [migrations.DeleteModel(name='CorporateEmail')]
