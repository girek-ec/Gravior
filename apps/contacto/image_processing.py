"""Contacto: optimizar archivos opcionales a WebP y retirar imágenes reemplazadas."""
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
    'hero_image': 2400, 'section_background_image': 2400,
    'form_decoration_image': 1200, 'tab_image': 1800, 'tab_decoration_image': 1000,
}

def optimize_contact_upload(field_file, field_name):
    uploaded = field_file.file
    try:
        uploaded.seek(0)
        with Image.open(uploaded) as original:
            if original.format not in {'JPEG', 'PNG', 'WEBP', 'GIF', 'BMP', 'TIFF', 'AVIF'}:
                raise ValidationError('Formato de imagen no admitido por el editor.')
            side = MAX_SIDE.get(field_name, 1600)
            if original.format == 'JPEG':
                original.draft('RGB', (side * 2, side * 2))
            result = ImageOps.exif_transpose(original)
            alpha = 'A' in result.getbands() or 'transparency' in result.info
            result = result.convert('RGBA' if alpha else 'RGB')
            result.thumbnail((side, side), Image.Resampling.LANCZOS)
            data = BytesIO()
            result.save(data, format='WEBP', quality=84, method=5)
    except ValidationError:
        raise
    except (OSError, ValueError, UnidentifiedImageError, Image.DecompressionBombError) as exc:
        raise ValidationError('No se pudo procesar la imagen; comprueba su integridad y recursos disponibles.') from exc
    finally:
        try:
            uploaded.seek(0)
        except (OSError, ValueError):
            pass
    filename = slugify(Path(field_file.name).stem)[:42] or 'contacto'
    optimized = ContentFile(data.getvalue(), name=f'{filename}-{uuid4().hex[:12]}.webp')
    optimized.content_type = 'image/webp'
    return optimized

def schedule_unused_contact_image_delete(name, storage):
    from apps.core.image_cleanup import schedule_unused_image_deletion
    schedule_unused_image_deletion(name, storage)

class ContactImageMixin:
    IMAGE_FIELDS = ()
    def save(self, *args, **kwargs):
        update_fields = kwargs.get('update_fields')
        fields = tuple(field for field in self.IMAGE_FIELDS if update_fields is None or field in update_fields)
        old = (type(self).objects.filter(pk=self.pk).values(*fields).first() or {}) if self.pk and fields else {}
        for field in fields:
            image = getattr(self, field)
            if image and not getattr(image, '_committed', True):
                setattr(self, field, optimize_contact_upload(image, field))
        result = super().save(*args, **kwargs)
        for field in fields:
            previous = old.get(field) or ''
            current = getattr(self, field).name or ''
            if previous and previous != current:
                schedule_unused_contact_image_delete(previous, type(self)._meta.get_field(field).storage)
        return result
