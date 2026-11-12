"""Optimización y limpieza centralizada de imágenes de todo GRAVIOR.

Importado desde CoreConfig.ready(). Trabaja solo con nuevos uploads y con
archivos reemplazados/eliminados, NUNCA ejecuta una limpieza masiva de media.
"""
import logging
from pathlib import Path

from django.apps import apps
from django.core.files.base import ContentFile
from django.db import models, transaction
from django.db.models.signals import pre_save, post_save, post_delete
from django.dispatch import receiver

from .image_utils import optimize_uploaded_image

logger = logging.getLogger(__name__)

# ICO: excepción explícita para no romper iconos y su MIME en navegadores.
EXCLUDED_IMAGE_FIELDS = {('core', 'siteconfiguration', 'favicon')}


def image_fields_for(instance):
    return [field for field in instance._meta.concrete_fields if isinstance(field, models.ImageField)]


def _image_options(field):
    name = field.name.lower()
    if 'logo' in name or 'isotype' in name or 'isotipo' in name:
        return {'max_dimension': 1400, 'quality': 92, 'lossless': True}
    if 'icon' in name or 'icono' in name:
        return {'max_dimension': 900, 'quality': 90, 'lossless': True}
    if any(term in name for term in ('hero', 'banner', 'background', 'cover')):
        return {'max_dimension': 2400, 'quality': 83}
    if any(term in name for term in ('thumbnail', 'miniatura', 'decoration', 'decoracion')):
        return {'max_dimension': 1400, 'quality': 83}
    return {'max_dimension': 2000, 'quality': 83}


def _is_preoptimized_content(field_file):
    """Evita recomprimir los WebP que ya generaron los optimizadores por app.

    UploadedFile de Admin no es ContentFile, aun cuando se llame *.webp.
    """
    return bool(field_file and not getattr(field_file, '_committed', True)
                and field_file.name.lower().endswith('.webp')
                and isinstance(field_file.file, ContentFile))


def _referenced_anywhere(path, using):
    """Conservador: devuelve True si algún FileField de cualquier app usa la ruta.

    Si una consulta falla, NO se borra el fichero. No supone que todos los
    FileField compartan storage; ante duda retiene el archivo.
    """
    for model in apps.get_models():
        if model._meta.proxy or model._meta.abstract or not model._meta.managed:
            continue
        for field in model._meta.concrete_fields:
            if not isinstance(field, models.FileField):
                continue
            try:
                if model._base_manager.using(using).filter(**{field.name: path}).exists():
                    return True
            except Exception:
                logger.exception('No se puede comprobar referencia a %s en %s.%s: se conserva', path, model.__name__, field.name)
                return True
    return False


def schedule_unused_image_deletion(path, storage, *, using='default'):
    """Programa borrado tras commit, solo si ninguna app sigue usando esa ruta.

    Es posible que URLs externas o rutas construidas dinámicamente utilicen la
    ruta aunque no esté en un FileField: ante esa necesidad, se debe auditar.
    """
    if not path:
        return
    path = str(path)
    def cleanup():
        if _referenced_anywhere(path, using):
            return
        try:
            if storage.exists(path):
                storage.delete(path)
        except Exception:
            logger.exception('No se pudo retirar archivo reemplazado: %s', path)
    transaction.on_commit(cleanup, using=using, robust=True)


@receiver(pre_save, dispatch_uid='gravior_webp_global_pre_save_v1')
def prepare_images(sender, instance, using, update_fields=None, **kwargs):
    if not isinstance(instance, models.Model) or instance._meta.proxy:
        return
    fields = image_fields_for(instance)
    if not fields:
        return
    selected = set(update_fields) if update_fields is not None else None
    previous = {}
    if instance.pk:
        names = [f.name for f in fields if selected is None or f.name in selected]
        if names:
            try:
                previous = sender._base_manager.using(using).filter(pk=instance.pk).values(*names).first() or {}
            except Exception:
                # Fallar de manera segura: no se elimina nada si no hay lectura confiable.
                logger.exception('No se pudo leer estado anterior de %s', sender.__name__)
                previous = {}
    pending = []
    for field in fields:
        if selected is not None and field.name not in selected:
            continue
        file = getattr(instance, field.name, None)
        old_path = previous.get(field.name) or ''
        if file and not getattr(file, '_committed', True):
            key = (instance._meta.app_label, instance._meta.model_name, field.name)
            if key not in EXCLUDED_IMAGE_FIELDS and not _is_preoptimized_content(file):
                options = _image_options(field)
                setattr(instance, field.name, optimize_uploaded_image(file, **options))
                file = getattr(instance, field.name)
        new_path = getattr(file, 'name', '') if file else ''
        # Si cambia el archivo pero la nueva subida reutiliza el mismo nombre,
        # también se retiene la ruta: no se puede distinguir aún en BD.
        if old_path and (old_path != new_path or (file and not getattr(file, '_committed', True))):
            pending.append((old_path, field.storage))
    instance._gravior_global_images_pending = pending


@receiver(post_save, dispatch_uid='gravior_webp_global_post_save_v1')
def clean_replaced_images(sender, instance, using, **kwargs):
    pending = getattr(instance, '_gravior_global_images_pending', ())
    for name, storage in pending:
        schedule_unused_image_deletion(name, storage, using=using)
    if hasattr(instance, '_gravior_global_images_pending'):
        delattr(instance, '_gravior_global_images_pending')


@receiver(post_delete, dispatch_uid='gravior_webp_global_post_delete_v1')
def clean_deleted_images(sender, instance, using, **kwargs):
    if not isinstance(instance, models.Model) or instance._meta.proxy:
        return
    for field in image_fields_for(instance):
        file = getattr(instance, field.name, None)
        name = getattr(file, 'name', '') if file else ''
        if name:
            schedule_unused_image_deletion(name, field.storage, using=using)
