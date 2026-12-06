"""GRAVIOR Equipo: optimización única WebP y limpieza segura de fotos sustituidas.
Las restricciones reales siguen siendo las del servidor, Pillow y el almacenamiento.
"""
from io import BytesIO
from pathlib import Path
from uuid import uuid4
from PIL import Image, ImageOps, UnidentifiedImageError
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.db import transaction
from django.db.models import Q
from django.utils.text import slugify

IMAGE_SIZE = {'photo': 1600, 'contact_photo': 1800, 'hero_image': 2400, 'intro_decoration_image': 1400, 'intro_round_image': 700, 'section_decoration_image': 1800}


def optimize_team_upload(field_file, field_name):
    uploaded = field_file.file
    try:
        uploaded.seek(0)
        with Image.open(uploaded) as image:
            if image.format not in {'JPEG', 'PNG', 'WEBP', 'GIF', 'BMP', 'TIFF', 'AVIF'}:
                raise ValidationError('Solo se admiten formatos de imagen reconocidos por Pillow.')
            max_side = IMAGE_SIZE.get(field_name, 1600)
            if image.format == 'JPEG':
                image.draft('RGB', (max_side * 2, max_side * 2))
            image = ImageOps.exif_transpose(image)
            use_alpha = 'A' in image.getbands() or 'transparency' in image.info
            image = image.convert('RGBA' if use_alpha else 'RGB')
            image.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)
            buffer = BytesIO()
            image.save(buffer, format='WEBP', quality=83, method=5)
    except ValidationError:
        raise
    except (OSError, ValueError, UnidentifiedImageError, Image.DecompressionBombError) as exc:
        raise ValidationError('La imagen no pudo procesarse. Revisa el formato o los recursos del servidor.') from exc
    finally:
        try:
            uploaded.seek(0)
        except (OSError, ValueError):
            pass
    name = slugify(Path(field_file.name).stem)[:48] or 'gravior-equipo'
    content = ContentFile(buffer.getvalue(), name=f'{name}-{uuid4().hex[:12]}.webp')
    content.content_type = 'image/webp'
    return content


def schedule_unused_team_image_delete(name, storage):
    from apps.core.image_cleanup import schedule_unused_image_deletion
    schedule_unused_image_deletion(name, storage)


class TeamImageMixin:
    IMAGE_FIELDS = ()
    def save(self, *args, **kwargs):
        update_fields = kwargs.get('update_fields')
        fields = tuple(f for f in self.IMAGE_FIELDS if update_fields is None or f in update_fields)
        old = type(self).objects.filter(pk=self.pk).values(*fields).first() if self.pk and fields else None
        old = old or {}
        for field in fields:
            file = getattr(self, field)
            if file and not getattr(file, '_committed', True):
                setattr(self, field, optimize_team_upload(file, field))
        result = super().save(*args, **kwargs)
        for field in fields:
            prior = old.get(field) or ''
            current = getattr(self, field).name or ''
            if prior and prior != current:
                schedule_unused_team_image_delete(prior, type(self)._meta.get_field(field).storage)
        return result
