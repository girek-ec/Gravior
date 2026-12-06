from django.test import SimpleTestCase
from django.template.loader import get_template
from apps.core.seo import auto_texts
from .models import NewsPage


class NewsPageContentTests(SimpleTestCase):
    def test_fields_match_public_page(self):
        fields = {field.name for field in NewsPage._meta.fields}
        self.assertTrue({'page_title', 'hero_heading', 'hero_image', 'documents_heading', 'cards_heading', 'cards_description'}.issubset(fields))
        self.assertFalse(fields.intersection(('decoration_image', 'intro_image', 'intro_eyebrow', 'intro_heading', 'intro_description', 'primary_button_text', 'primary_button_url', 'secondary_button_text', 'secondary_button_url', 'proof_image', 'proof_highlight', 'proof_caption')))
        self.assertEqual(NewsPage.IMAGE_FIELDS, ('hero_image',))

    def test_seo_uses_real_description(self):
        page = NewsPage(cards_description='Descripción visible de noticias.')
        self.assertEqual(auto_texts('actualidad', page)[1], page.cards_description)

    def test_template_uses_documents_heading(self):
        source = get_template('gravior/actualidad.html').template.source
        self.assertIn('news_page.documents_heading', source)
        self.assertIn('for document in pdf_documents', source)
        for name in ('decoration_image', 'intro_image', 'intro_eyebrow', 'intro_heading', 'intro_description', 'primary_button_text', 'primary_button_url', 'secondary_button_text', 'secondary_button_url', 'proof_image', 'proof_highlight', 'proof_caption'):
            self.assertNotIn('news_page.' + name, source)
