from django.core.exceptions import FieldDoesNotExist, ValidationError
from django.test import SimpleTestCase
from .models import Post
from .admin import PostForm


class EncuadresActualidadTests(SimpleTestCase):
    def test_fotografia_unica(self):
        self.assertEqual(Post.IMAGE_FIELDS, ('main_image',))
        with self.assertRaises(FieldDoesNotExist):
            Post._meta.get_field('thumbnail')
        self.assertNotIn('thumbnail', PostForm.base_fields)

    def test_encuadres_independientes(self):
        post = Post(main_image='blog/imagen.webp', card_focus_x=15, card_focus_y=20, card_zoom=140,
                    detail_focus_x=80, detail_focus_y=65, detail_zoom=110)
        self.assertIn('object-position:15% 20%', post.card_crop_style)
        self.assertIn('scale(1.40)', post.card_crop_style)
        self.assertIn('object-position:80% 65%', post.detail_crop_style)
        self.assertIn('scale(1.10)', post.detail_crop_style)
        self.assertEqual(post.main_image.name, 'blog/imagen.webp')

    def test_respaldo_centrado(self):
        post = Post(card_focus_x=0, card_zoom=200, detail_focus_y=100)
        for style in (post.card_crop_style, post.detail_crop_style):
            self.assertIn('object-position:50% 50%', style)
            self.assertIn('scale(1.00)', style)

    def test_limites(self):
        post = Post(card_zoom=201)
        with self.assertRaises(ValidationError):
            Post._meta.get_field('card_zoom').clean(post.card_zoom, post)
        with self.assertRaises(ValidationError):
            Post._meta.get_field('detail_focus_x').clean(101, post)
