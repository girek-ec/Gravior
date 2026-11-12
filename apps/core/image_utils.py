"""Conversión central de imágenes públicas de GRAVIOR a WebP.
Abarca las subidas al Admin y las guardadas desde modelos. No edita media existente.
Los SVG y los iconos ICO no se convierten automáticamente a imagen rasterizada.
"""
from io import BytesIO
from pathlib import Path
from uuid import uuid4
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.utils.text import slugify
from PIL import Image, ImageOps, UnidentifiedImageError

SUPPORTED = {'JPEG', 'PNG', 'WEBP', 'GIF', 'BMP', 'TIFF', 'AVIF'}

def optimize_uploaded_image(uploaded_file, *, max_dimension=2200, quality=83, lossless=False):
    """Devuelve una imagen WebP optimizada con nombre único, sin modificar el origen.

    No expande imágenes pequeñas, aplica orientación EXIF y conserva alfa.
    GIF animados: se exporta el primer cuadro; no se preserva la animación.
    La operación consume memoria y puede fallar con imágenes enormes; Pillow
    mantiene sus defensas contra bombas de descompresión.
    """
    if not uploaded_file:
        return uploaded_file
    source = getattr(uploaded_file, 'file', uploaded_file)
    try:
        source.seek(0)
        with Image.open(source) as original:
            if original.format not in SUPPORTED:
                raise ValidationError('Formato no admitido. Utiliza JPG, PNG, WebP, GIF, BMP o TIFF compatible.')
            if original.format == 'JPEG':
                original.draft('RGB', (max_dimension * 2, max_dimension * 2))
            frame = ImageOps.exif_transpose(original)
            has_alpha = 'A' in frame.getbands() or 'transparency' in frame.info
            frame = frame.convert('RGBA' if has_alpha else 'RGB')
            frame.thumbnail((max_dimension, max_dimension), Image.Resampling.LANCZOS)
            with BytesIO() as buffer:
                options = {'format': 'WEBP', 'method': 5}
                if lossless:
                    options['lossless'] = True
                else:
                    options['quality'] = quality
                frame.save(buffer, **options)
                result = buffer.getvalue()
    except ValidationError:
        raise
    except (UnidentifiedImageError, OSError, ValueError, SyntaxError, Image.DecompressionBombError) as exc:
        raise ValidationError('La imagen no pudo procesarse con seguridad. Comprueba el archivo y su resolución.') from exc
    finally:
        try:
            source.seek(0)
        except (OSError, ValueError, AttributeError):
            pass
    filename = getattr(uploaded_file, 'name', '') or getattr(source, 'name', '') or 'imagen'
    stem = slugify(Path(filename).stem)[:48] or 'imagen'
    output = ContentFile(result, name=f'{stem}-{uuid4().hex[:12]}.webp')
    output.content_type = 'image/webp'
    return output
