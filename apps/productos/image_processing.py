"""Optimiza cada imagen nueva de Producto ANTES de guardarla en MEDIA_ROOT.
El archivo de origen nunca se almacena como JPG/PNG: solo se guarda un WebP.
El procesamiento no restringe el peso original; limita la resolución de salida.
Pillow mantiene sus protecciones contra imágenes maliciosas/descompresión masiva.
"""
from io import BytesIO
from pathlib import Path
from uuid import uuid4
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.utils.text import slugify
from PIL import Image, ImageOps, UnidentifiedImageError

ALLOWED_IMAGE_FORMATS = {"JPEG", "PNG", "WEBP"}
MAX_OUTPUT_SIDE = {"main_image": 2200, "banner_image": 2200, "card_side_image": 1400}
WEBP_QUALITY = 82

def optimize_product_upload(field_file):
    """Genera un nuevo WebP (RGB o RGBA) con nombre único, sin conservar el origen."""
    uploaded = field_file.file
    field_name = getattr(getattr(field_file, 'field', None), 'name', 'main_image')
    max_side = MAX_OUTPUT_SIDE.get(field_name, 2200)
    try:
        uploaded.seek(0)
        with Image.open(uploaded) as source:
            if source.format not in ALLOWED_IMAGE_FORMATS:
                raise ValidationError('Formato no admitido. Utiliza JPG, JPEG, PNG o WebP.')
            oriented = ImageOps.exif_transpose(source)
            has_alpha = 'A' in oriented.getbands() or 'transparency' in oriented.info
            target_mode = 'RGBA' if has_alpha else 'RGB'
            if oriented.mode != target_mode:
                oriented = oriented.convert(target_mode)
            # No se deforma ni amplía: mantiene la proporción de la imagen.
            oriented.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)
            with BytesIO() as buffer:
                oriented.save(buffer, format='WEBP', quality=WEBP_QUALITY, method=6)
                optimized = buffer.getvalue()
    except (UnidentifiedImageError, OSError, ValueError, SyntaxError, Image.DecompressionBombError) as exc:
        raise ValidationError('El archivo no es una imagen válida o supera la capacidad de procesamiento seguro.') from exc
    finally:
        try:
            uploaded.seek(0)
        except (OSError, ValueError):
            pass
    base_name = slugify(Path(field_file.name).stem)[:45] or 'producto'
    output = ContentFile(optimized, name=f'{base_name}-{uuid4().hex[:12]}.webp')
    output.content_type = 'image/webp'
    return output
