"""WebP de instalaciones: se guarda solo la imagen procesada, no el original.
No restringe peso ni dimensiones de entrada con valores arbitrarios; Pillow,
RAM, límites HTTP y almacenamiento conservan sus protecciones.
"""
from io import BytesIO
from pathlib import Path
from uuid import uuid4
from PIL import Image, ImageOps, UnidentifiedImageError
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.utils.text import slugify

MAX_SIDE = {'main_image': 2200, 'image': 2200, 'hero_image': 2200, 'intro_image': 2000, 'intro_decoration_image': 900,
            'strip_decoration_image': 900, 'strip_icon_image': 600, 'purpose_decoration_image': 900,
            'purpose_figure_image': 1800, 'closing_decoration_image': 800, 'closing_banner_image': 2200,
            'closing_icon_image': 600, 'icon_image': 600}
SUPPORTED = {'JPEG', 'PNG', 'WEBP', 'GIF', 'BMP', 'TIFF', 'AVIF', 'HEIF'}

def optimize_facility_upload(image_file, field_name):
    uploaded = image_file.file
    try:
        uploaded.seek(0)
        with Image.open(uploaded) as source:
            if source.format not in SUPPORTED:
                raise ValidationError('Utiliza una imagen JPG, PNG, WebP, GIF, BMP, TIFF o AVIF compatible.')
            # Si la foto es gigantesca, aprovecha el escalado de decodificación de JPEG.
            if source.format == 'JPEG':
                source.draft('RGB', (MAX_SIDE.get(field_name, 2000) * 2,) * 2)
            oriented = ImageOps.exif_transpose(source)
            alpha = 'A' in oriented.getbands() or 'transparency' in oriented.info
            oriented = oriented.convert('RGBA' if alpha else 'RGB')
            max_side = MAX_SIDE.get(field_name, 2000)
            oriented.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)
            output = BytesIO()
            oriented.save(output, 'WEBP', quality=82, method=5)
            content = output.getvalue()
    except ValidationError:
        raise
    except (OSError, ValueError, SyntaxError, UnidentifiedImageError, Image.DecompressionBombError) as exc:
        raise ValidationError('No se pudo procesar la imagen. Revisa el archivo y los recursos del servidor.') from exc
    finally:
        try:
            uploaded.seek(0)
        except (OSError, ValueError):
            pass
    basename = slugify(Path(image_file.name).stem)[:50] or 'instalaciones'
    result = ContentFile(content, name=f'{basename}-{uuid4().hex[:12]}.webp')
    result.content_type = 'image/webp'
    return result
