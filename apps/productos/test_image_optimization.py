"""Pruebas de conversión, reemplazo, eliminación y conservación de dimensiones.
Ejecutar: python manage.py test apps.productos.test_image_optimization
"""
import shutil
import tempfile
from io import BytesIO
from pathlib import Path

from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from PIL import Image

from .models import Product, ProductCategory


def uploaded_image(filename, size=(126, 91), mode='RGB', format='JPEG'):
    buffer = BytesIO()
    color = (236, 185, 84, 132) if mode == 'RGBA' else (236, 185, 84)
    Image.new(mode, size, color).save(buffer, format=format)
    mime = 'image/png' if format == 'PNG' else 'image/jpeg'
    return SimpleUploadedFile(filename, buffer.getvalue(), content_type=mime)


class ProductImageOptimizationTests(TestCase):
    def setUp(self):
        self.media_dir = tempfile.mkdtemp(prefix='gravior-product-webp-')
        self.override = override_settings(MEDIA_ROOT=self.media_dir)
        self.override.enable()
        self.category = ProductCategory.objects.create(name='Línea de genética avícola')

    def tearDown(self):
        self.override.disable()
        shutil.rmtree(self.media_dir, ignore_errors=True)

    def make_product(self):
        return Product.objects.create(
            name='Pollito Cobb500', category=self.category,
            summary='Producto demostrativo', description='Descripción de prueba',
            main_image=uploaded_image('original.jpg', size=(126, 91)),
        )

    def test_jpg_upload_only_saves_webp_without_resizing(self):
        product = self.make_product()
        self.assertTrue(product.main_image.name.endswith('.webp'))
        self.assertTrue(Path(product.main_image.path).exists())
        with Image.open(product.main_image.path) as image:
            self.assertEqual(image.format, 'WEBP')
            self.assertEqual(image.size, (126, 91))
        self.assertEqual(list(Path(self.media_dir).rglob('*.jpg')), [])

    def test_replacing_image_deletes_previous_after_successful_save(self):
        product = self.make_product()
        previous = product.main_image.path
        product.main_image = uploaded_image('nueva.png', (150, 100), mode='RGBA', format='PNG')
        with self.captureOnCommitCallbacks(execute=True):
            product.save()
        self.assertFalse(Path(previous).exists())
        self.assertTrue(product.main_image.name.endswith('.webp'))
        with Image.open(product.main_image.path) as image:
            self.assertEqual(image.size, (150, 100))
            self.assertEqual(image.mode, 'RGBA')

    def test_all_three_image_fields_are_optimized(self):
        product = self.make_product()
        product.banner_image = uploaded_image('cabecera.jpg', size=(220, 110))
        product.card_side_image = uploaded_image('lateral.png', size=(65, 195), mode='RGBA', format='PNG')
        product.save()
        for key, dimensions in [('main_image', (126, 91)), ('banner_image', (220, 110)),
                                ('card_side_image', (65, 195))]:
            field = getattr(product, key)
            self.assertTrue(field.name.endswith('.webp'))
            with Image.open(field.path) as image:
                self.assertEqual(image.size, dimensions)

    def test_clearing_optional_image_deletes_previous(self):
        product = self.make_product()
        product.banner_image = uploaded_image('cabecera.jpg')
        product.save()
        previous = product.banner_image.path
        product.banner_image = None
        with self.captureOnCommitCallbacks(execute=True):
            product.save()
        self.assertFalse(Path(previous).exists())

    def test_non_image_edit_keeps_existing_image_unchanged(self):
        product = self.make_product()
        old_name = product.main_image.name
        product.summary = 'Resumen actualizado'
        product.save()
        self.assertEqual(old_name, product.main_image.name)

    def test_invalid_upload_does_not_replace_previous(self):
        product = self.make_product()
        previous = product.main_image.path
        product.main_image = SimpleUploadedFile('falsa.jpg', b'no-es-una-imagen', content_type='image/jpeg')
        with self.assertRaises(ValidationError):
            product.save()
        self.assertTrue(Path(previous).exists())
        self.assertEqual(Product.objects.get(pk=product.pk).main_image.name, Path(previous).relative_to(self.media_dir).as_posix())

    def test_delete_product_cleans_all_image_files(self):
        product = self.make_product()
        product.banner_image = uploaded_image('cabecera.jpg')
        product.card_side_image = uploaded_image('lateral.jpg')
        product.save()
        names = [getattr(product, key).path for key in Product.IMAGE_FIELDS]
        with self.captureOnCommitCallbacks(execute=True):
            product.delete()
        self.assertTrue(all(not Path(name).exists() for name in names))

    def test_rollback_keeps_old_image_until_commit(self):
        product = self.make_product()
        previous = product.main_image.path
        product.main_image = uploaded_image('nueva.jpg', size=(180, 100))
        with self.captureOnCommitCallbacks(execute=False) as callbacks:
            product.save()
        self.assertTrue(callbacks)
        self.assertTrue(Path(previous).exists())
