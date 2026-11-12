"""Actualidad: conversión WebP de subidas y limpieza conservadora al reemplazar imágenes."""
from io import BytesIO
from pathlib import Path
from uuid import uuid4
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.db import transaction
from django.db.models import Q
from django.utils.text import slugify
from PIL import Image, ImageOps, UnidentifiedImageError
MAX_SIDE = {'main_image': 2400, 'thumbnail': 1200, 'hero_image': 2400, 'decoration_image': 1400, 'intro_image': 2100, 'proof_image': 1100}

def optimize_news_upload(field_file, field_name):
    uploaded = field_file.file
    try:
        uploaded.seek(0)
        with Image.open(uploaded) as original:
            if original.format not in {'JPEG', 'PNG', 'WEBP', 'GIF', 'BMP', 'TIFF', 'AVIF'}:
                raise ValidationError('Formato no admitido. Utiliza una imagen válida reconocida por Pillow.')
            side = MAX_SIDE.get(field_name, 1800)
            if original.format == 'JPEG':
                original.draft('RGB', (side * 2, side * 2))
            result = ImageOps.exif_transpose(original)
            alpha = 'A' in result.getbands() or 'transparency' in result.info
            result = result.convert('RGBA' if alpha else 'RGB')
            result.thumbnail((side, side), Image.Resampling.LANCZOS)
            output = BytesIO()
            result.save(output, format='WEBP', quality=84, method=5)
    except ValidationError:
        raise
    except (OSError, ValueError, UnidentifiedImageError, Image.DecompressionBombError) as exc:
        raise ValidationError('No se pudo optimizar la imagen; revisa formato, integridad o recursos disponibles.') from exc
    finally:
        try:
            uploaded.seek(0)
        except (OSError, ValueError):
            pass
    name = slugify(Path(field_file.name).stem)[:42] or 'gravior-noticia'
    content = ContentFile(output.getvalue(), name=f'{name}-{uuid4().hex[:12]}.webp')
    content.content_type = 'image/webp'
    return content

def schedule_unused_post_image_delete(name, storage):
    from apps.core.image_cleanup import schedule_unused_image_deletion
    schedule_unused_image_deletion(name, storage)

class PostImageMixin:
    IMAGE_FIELDS = ()
    def save(self, *args, **kwargs):
        update_fields = kwargs.get('update_fields')
        fields = tuple(f for f in self.IMAGE_FIELDS if update_fields is None or f in update_fields)
        old = type(self).objects.filter(pk=self.pk).values(*fields).first() if self.pk and fields else None
        old = old or {}
        for field in fields:
            img = getattr(self, field)
            if img and not getattr(img, '_committed', True):
                setattr(self, field, optimize_news_upload(img, field))
        obj = super().save(*args, **kwargs)
        for field in fields:
            before = old.get(field) or ''
            after = getattr(self, field).name or ''
            if before and before != after:
                schedule_unused_post_image_delete(before, type(self)._meta.get_field(field).storage)
        return obj
