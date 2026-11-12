"""Aliados: subir imágenes opcionales, almacenar solo WebP y retirar versiones reemplazadas.
Las limitaciones de memoria, Pillow, proxy y servidor continúan aplicándose.
"""
from io import BytesIO
from pathlib import Path
from uuid import uuid4

from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.db import transaction
from django.db.models import Q
from django.utils.text import slugify
from PIL import Image, ImageOps, UnidentifiedImageError

MAX_SIDE = {
    'logo': 1600, 'image': 1800, 'hero_image': 2400,
    'intro_image': 2000, 'decoration_image': 1200, 'proof_image': 1000,
}


def optimize_partner_upload(file, field_name):
    uploaded = file.file
    try:
        uploaded.seek(0)
        with Image.open(uploaded) as image:
            if image.format not in {'JPEG', 'PNG', 'WEBP', 'GIF', 'BMP', 'TIFF', 'AVIF'}:
                raise ValidationError('Formato no admitido. Usa una fotografía o logotipo en un formato de imagen reconocido por Pillow.')
            side = MAX_SIDE.get(field_name, 1800)
            if image.format == 'JPEG':
                image.draft('RGB', (side * 2, side * 2))
            image = ImageOps.exif_transpose(image)
            alpha = 'A' in image.getbands() or 'transparency' in image.info
            image = image.convert('RGBA' if alpha else 'RGB')
            image.thumbnail((side, side), Image.Resampling.LANCZOS)
            buffer = BytesIO()
            if field_name == 'logo':
                # Logotipos oficiales: no alterar colores y mantener transparencia.
                image.save(buffer, 'WEBP', lossless=True, method=6)
            else:
                image.save(buffer, 'WEBP', quality=83, method=5)
    except ValidationError:
        raise
    except (OSError, ValueError, UnidentifiedImageError, Image.DecompressionBombError) as exc:
        raise ValidationError('No se pudo procesar la imagen. Comprueba su formato y las limitaciones del servidor.') from exc
    finally:
        try:
            uploaded.seek(0)
        except (OSError, ValueError):
            pass
    stem = slugify(Path(file.name).stem)[:42] or 'gravior-aliados'
    result = ContentFile(buffer.getvalue(), name=f'{stem}-{uuid4().hex[:12]}.webp')
    result.content_type = 'image/webp'
    return result


def schedule_partner_image_deletion(filename, storage):
    from apps.core.image_cleanup import schedule_unused_image_deletion
    schedule_unused_image_deletion(filename, storage)


class PartnerImageMixin:
    IMAGE_FIELDS = ()

    def save(self, *args, **kwargs):
        update_fields = kwargs.get('update_fields')
        fields = tuple(f for f in self.IMAGE_FIELDS if update_fields is None or f in update_fields)
        previous = type(self).objects.filter(pk=self.pk).values(*fields).first() if self.pk and fields else None
        previous = previous or {}
        for name in fields:
            uploaded = getattr(self, name)
            if uploaded and not getattr(uploaded, '_committed', True):
                setattr(self, name, optimize_partner_upload(uploaded, name))
        result = super().save(*args, **kwargs)
        for name in fields:
            old_name = previous.get(name) or ''
            current_name = getattr(self, name).name or ''
            if old_name and old_name != current_name:
                schedule_partner_image_deletion(old_name, type(self)._meta.get_field(name).storage)
        return result
