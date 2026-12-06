from copy import copy
from datetime import timedelta
from io import StringIO
from unittest import mock

from django import forms
from django.contrib.auth import get_user_model
from django.core import mail
from django.core.cache import cache
from django.core.management import call_command
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from apps.actualidad.models import Post, PostCategory
from apps.contacto.forms import ContactForm
from apps.contacto.models import ContactReason

from .models import CorporateEmail, SiteConfiguration
from .tests_bloque_b import TempMediaMixin

VALID_DATA = {
    'name': 'Persona de prueba', 'email': 'persona@example.com', 'company': 'Empresa',
    'message': 'Quisiera recibir información sobre las soluciones disponibles.', 'privacy_accepted': 'on',
}

class SeedEMixin(TempMediaMixin):
    def seed_e(self, *args):
        out = StringIO()
        call_command('seed_bloque_e', *args, stdout=out)
        return out.getvalue()

class SeedBloqueETests(SeedEMixin, TestCase):
    def test_seed_loads_posts_and_reasons(self):
        self.seed_e()
        self.assertEqual(PostCategory.objects.count(), 4)
        self.assertEqual(Post.objects.count(), 6)
        self.assertEqual(Post.objects.published().count(), 6)
        self.assertEqual(ContactReason.objects.count(), 5)
        for post in Post.objects.all():
            for field in ('excerpt', 'content', 'author', 'seo_title', 'seo_description'):
                self.assertTrue(getattr(post, field), field)
            self.assertGreaterEqual(len(post.paragraphs), 2)

    def test_idempotent_and_fill_blanks(self):
        self.seed_e()
        Post.objects.filter(title__startswith='Claves').update(author='', excerpt='Resumen del cliente')
        self.seed_e()
        self.assertEqual(Post.objects.count(), 6)
        output = self.seed_e('--fill-blanks')
        post = Post.objects.get(title__startswith='Claves')
        self.assertEqual(post.author, 'Equipo GRAVIOR')
        self.assertEqual(post.excerpt, 'Resumen del cliente')
        self.assertIn('author', output)
        self.assertIn('No había campos vacíos', self.seed_e('--fill-blanks'))

class ActualidadViewsTests(SeedEMixin, TestCase):
    def test_empty_tables(self):
        self.assertEqual(self.client.get('/actualidad/').status_code, 200)
        self.assertNotContains(self.client.get('/actualidad/'), '<li class="grv-news-item transition-inner-all">')
        self.assertEqual(self.client.get('/actualidad/cualquiera/').status_code, 404)

    def test_list_filter_and_pagination(self):
        self.seed_e()
        response = self.client.get('/actualidad/')
        self.assertContains(response, '<li class="grv-news-item transition-inner-all">', count=6)
        self.assertNotContains(response, 'fa-heart')
        self.assertContains(self.client.get('/actualidad/?categoria=bioseguridad'), '<li class="grv-news-item transition-inner-all">', count=2)
        category = PostCategory.objects.get(name='Genética')
        for i in range(10):
            Post.objects.create(category=category, title=f'Nota {i}', excerpt='x', content='Texto de la nota.',
                                main_image='blog/x.jpg')
        response = self.client.get('/actualidad/')
        self.assertContains(response, '<li class="grv-news-item transition-inner-all">', count=9)
        self.assertContains(response, 'aria-label="Páginas de noticias"')
        self.assertContains(self.client.get('/actualidad/?page=2'), '<li class="grv-news-item transition-inner-all">', count=7)

    def test_only_current_posts_are_public(self):
        self.seed_e()
        future = Post.objects.get(title__startswith='Claves')
        future.published_at = timezone.now() + timedelta(days=3)
        future.save()
        draft = Post.objects.get(title__startswith='Bioseguridad:')
        draft.is_published = False
        draft.save()
        PostCategory.objects.filter(name='Tecnología').update(is_active=False)
        response = self.client.get('/actualidad/')
        self.assertContains(response, '<li class="grv-news-item transition-inner-all">', count=3)
        for post in (future, draft, Post.objects.get(category__name='Tecnología')):
            self.assertEqual(self.client.get(post.get_absolute_url()).status_code, 404)

    def test_detail_page(self):
        self.seed_e()
        post = Post.objects.get(title__startswith='Claves')
        response = self.client.get(post.get_absolute_url())
        self.assertContains(response, f'<title>{post.seo_title}</title>', html=True)
        self.assertContains(response, post.excerpt)
        self.assertContains(response, 'Artículos relacionados')
        self.assertContains(response, 'sharer.php?u=http%3A%2F%2Ftestserver%2Factualidad%2F')
        for leftover in ('Morbi ultricies', 'contact-form.php', '17 July 2020', 'Post Comment'):
            self.assertNotContains(response, leftover)

    def test_content_is_escaped(self):
        self.seed_e()
        post = Post.objects.get(title__startswith='Claves')
        post.content = 'Primer párrafo con <b>negrita</b>\n\n<script>alert(1)</script> segundo'
        post.save()
        response = self.client.get(post.get_absolute_url())
        self.assertNotContains(response, '<script>alert(1)</script>')
        self.assertContains(response, '&lt;b&gt;negrita&lt;/b&gt;')
        self.assertContains(response, '&lt;script&gt;alert(1)&lt;/script&gt;')

@override_settings(
    CONTACT_RATE_LIMIT=3, CONTACT_RATE_WINDOW=3600,
    EMAIL_BACKEND='django.core.mail.backends.smtp.EmailBackend',
    EMAIL_HOST='smtp.example.invalid', EMAIL_PORT=465, EMAIL_USE_SSL=True, EMAIL_USE_TLS=False,
    EMAIL_HOST_USER='notificaciones@example.com', EMAIL_HOST_PASSWORD='solo-pruebas',
    DEFAULT_FROM_EMAIL='notificaciones@example.com',
    CONTACT_RECIPIENT_EMAIL='respaldo@example.com',
    CACHES={'default': {'BACKEND': 'django.core.cache.backends.locmem.LocMemCache', 'LOCATION': 'gravior-contact-tests'}},
)
class ContactFormTests(TestCase):
    def setUp(self):
        cache.clear()
        self.addCleanup(cache.clear)
        # El servicio exige SMTP. Sustituir solo el transporte por memoria:
        # no se abre ninguna conexión de red ni se usan credenciales reales.
        memory_backend = mail.get_connection(backend='django.core.mail.backends.locmem.EmailBackend')
        def simulate_smtp(backend, email_messages):
            # locmem copia los mensajes en profundidad; no incluir la conexión
            # SMTP original, que contiene un bloqueo de hilos no serializable.
            snapshots = []
            for message in email_messages:
                snapshot = copy(message)
                snapshot.connection = None
                snapshots.append(snapshot)
            return memory_backend.send_messages(snapshots)
        transport = mock.patch('django.core.mail.backends.smtp.EmailBackend.send_messages',
                               autospec=True, side_effect=simulate_smtp)
        self.transport = transport.start()
        self.addCleanup(transport.stop)
        self.reason = ContactReason.objects.create(name='Productos', order=1)
        ContactReason.objects.create(name='Inactivo', order=2, is_active=False)
        self.config = SiteConfiguration.objects.create(
            company_name='Empresa', logo='site/l.png', short_description='x',
            whatsapp_number='+593 99 000 0000', copyright_text='c',
            contact_email_enabled=True, contact_sender_name='GRAVIOR - Sitio web',
            contact_recipient_email='info@example.com', contact_extra_recipients='',
            contact_subject_prefix='[GRAVIOR WEB]', main_email='publico@example.com',
        )
        CorporateEmail.objects.create(label='Comercial', email='comercial@example.com',
                                      email_type=CorporateEmail.EmailType.COMMERCIAL)
    def post(self, **overrides):
        data = {**VALID_DATA, 'reason': self.reason.pk, **overrides}
        return self.client.post(reverse('contacto:index'), data)
    def test_valid_submission_sends_directly(self):
        response = self.post(name='  Persona \x07 de   prueba ')
        self.assertRedirects(response, reverse('contacto:index') + '#contact-form', fetch_redirect_response=False)
        self.assertEqual(len(mail.outbox), 1)
        self.transport.assert_called_once()
        sent = mail.outbox[0]
        self.assertEqual(sent.from_email, 'GRAVIOR - Sitio web <notificaciones@example.com>')
        self.assertEqual(sent.to, ['info@example.com'])
        self.assertEqual(sent.reply_to, ['persona@example.com'])
        self.assertEqual(sent.subject, '[GRAVIOR WEB] Nueva solicitud de contacto')
        self.assertIn('Nombre y apellido: Persona de prueba', sent.body)
        self.assertIn('Motivo de consulta: Productos', sent.body)
        self.assertIn('Tratamiento de datos: Aceptado', sent.body)
        self.assertIn(VALID_DATA['message'], sent.body)
        self.assertEqual(len(sent.alternatives), 1)
        self.assertEqual(sent.alternatives[0][1], 'text/html')
        self.assertIn('Persona de prueba', sent.alternatives[0][0])
        self.assertContains(self.client.get(reverse('contacto:index')), 'Gracias por escribirnos')
    def test_form_is_independent_of_database_messages(self):
        form = ContactForm({**VALID_DATA, 'reason': self.reason.pk})
        self.assertNotIsInstance(form, forms.ModelForm)
        self.assertTrue(form.is_valid(), form.errors)
        data = form.get_message()
        self.assertEqual(data.reason_id, self.reason.pk)
        self.assertEqual(data.email, VALID_DATA['email'])
        self.assertFalse(hasattr(data, 'save'))
        self.assertEqual(len(mail.outbox), 0)
    def test_validation_errors(self):
        response = self.post(email='no-es-correo', message='corto', privacy_accepted='')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Escribe un correo electrónico válido.')
        self.assertContains(response, 'mínimo 10 caracteres')
        self.assertContains(response, 'Debes aceptar el tratamiento de tus datos')
        self.assertEqual(len(mail.outbox), 0)
        self.transport.assert_not_called()
    def test_inactive_reason_is_rejected(self):
        inactive = ContactReason.objects.get(name='Inactivo')
        response = self.post(reason=inactive.pk)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['form'].errors.get('reason'))
        self.assertEqual(len(mail.outbox), 0)
    def test_honeypot_discards_silently(self):
        response = self.post(website='https://spam.example.com')
        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(mail.outbox), 0)
        self.transport.assert_not_called()
    def test_rate_limit_per_ip(self):
        for _ in range(3):
            self.assertEqual(self.post().status_code, 302)
        response = self.post()
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Intenta nuevamente más tarde')
        self.assertEqual(len(mail.outbox), 3)
        other_ip = self.client.post(reverse('contacto:index'), {**VALID_DATA, 'reason': self.reason.pk},
                                    REMOTE_ADDR='10.0.0.9')
        self.assertEqual(other_ip.status_code, 302)
        self.assertEqual(len(mail.outbox), 4)
    def test_csrf_is_required(self):
        client = Client(enforce_csrf_checks=True)
        response = client.post(reverse('contacto:index'), VALID_DATA)
        self.assertEqual(response.status_code, 403)
        self.assertEqual(len(mail.outbox), 0)
    def test_email_failure_does_not_expose_internal_addresses(self):
        self.transport.side_effect = OSError('smtp caído: privado@example.com')
        with self.assertLogs('apps.contacto.services', level='ERROR') as logs:
            response = self.post()
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'No pudimos enviar tu mensaje')
        self.assertNotContains(response, 'smtp caído')
        self.assertNotContains(response, 'privado@example.com')
        self.assertNotContains(response, 'Gracias por escribirnos')
        self.assertEqual(len(mail.outbox), 0)
        self.assertNotIn('privado@example.com', '\n'.join(logs.output))
        self.transport.assert_called_once()
        self.assertIn('tipo=OSError', '\n'.join(logs.output))
    def test_smtp_zero_messages_is_failure(self):
        self.transport.side_effect = None
        self.transport.return_value = 0
        with self.assertLogs('apps.contacto.services', level='ERROR') as logs:
            response = self.post()
        self.assertContains(response, 'No pudimos enviar tu mensaje')
        self.assertEqual(len(mail.outbox), 0)
        self.transport.assert_called_once()
        self.assertIn('estado=no_aceptado', '\n'.join(logs.output))
    def test_recipient_fallbacks(self):
        self.assertEqual(self.post(reason='').status_code, 302)
        self.assertEqual(mail.outbox[-1].to, ['info@example.com'])
        self.config.contact_recipient_email = ''
        self.config.save(update_fields=['contact_recipient_email'])
        self.assertEqual(self.post().status_code, 302)
        self.assertEqual(mail.outbox[-1].to, ['respaldo@example.com'])
    def test_specific_recipient_and_hidden_copies(self):
        self.reason.recipient_email = 'ventas@example.com'
        self.reason.save(update_fields=['recipient_email'])
        self.config.contact_extra_recipients = 'ventas@example.com; copia@example.com, COPIA@example.com\notra@example.com'
        self.config.save(update_fields=['contact_extra_recipients'])
        self.assertEqual(self.post().status_code, 302)
        sent = mail.outbox[0]
        self.assertEqual(sent.to, ['ventas@example.com'])
        self.assertEqual(sent.bcc, ['copia@example.com', 'otra@example.com'])
        self.assertEqual(sent.cc, [])
        self.assertIsNone(sent.message().get('Bcc'))
    def test_disabled_sending(self):
        self.config.contact_email_enabled = False
        self.config.save(update_fields=['contact_email_enabled'])
        with self.assertLogs('apps.contacto.services', level='WARNING'):
            response = self.post()
        self.assertContains(response, 'No pudimos enviar tu mensaje')
        self.assertEqual(len(mail.outbox), 0)
        self.transport.assert_not_called()
    @override_settings(DEFAULT_FROM_EMAIL='no-autorizado@example.com')
    def test_sender_must_match_authenticated_account(self):
        with self.assertLogs('apps.contacto.services', level='ERROR'):
            response = self.post()
        self.assertContains(response, 'No pudimos enviar tu mensaje')
        self.transport.assert_not_called()
    def test_html_escapes_visitor_content(self):
        self.assertEqual(self.post(message='<script>alert(1)</script> Consulta de prueba.').status_code, 302)
        html = mail.outbox[0].alternatives[0][0]
        self.assertNotIn('<script>alert(1)</script>', html)
        self.assertIn('&lt;script&gt;alert(1)&lt;/script&gt;', html)

class ContactPageTests(TestCase):
    def test_page_without_configuration(self):
        response = self.client.get(reverse('contacto:index'))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'id="tab_eight1"')
        self.assertContains(response, 'name="privacy_accepted"')
        self.assertContains(response, 'csrfmiddlewaretoken')
        self.assertNotContains(response, 'class="btn btn-medium btn-round-edge btn-dark-gray btn-slide-right submit"')

    def test_page_shows_site_data(self):
        from apps.equipo.models import TeamDepartment, TeamMember

        SiteConfiguration.objects.create(
            company_name='Empresa', logo='site/l.png', short_description='x', copyright_text='c',
            whatsapp_number='+593 00 000 0000', phone='+593 00 000 0001', address='Dirección de prueba',
            business_hours='Horario de prueba', google_maps_url='https://maps.example.com/lugar')
        CorporateEmail.objects.create(label='Comercial', email='comercial@example.com')
        department = TeamDepartment.objects.create(
            name='Comercial', slug='comercial', is_active=True, show_in_contact=True)
        TeamMember.objects.create(
            name='Contacto comercial', position='Asesor comercial', short_bio='Atención comercial',
            department=department, email='comercial@example.com',
            phone='+593 00 000 0001', whatsapp='+593 00 000 0000',
            is_active=True, show_in_contact=True)
        response = self.client.get(reverse('contacto:index'))
        self.assertContains(response, 'id="tab_eight1"')
        self.assertContains(response, 'Contacto comercial')
        for text in ('mailto:comercial@example.com', 'tel:+593000000001',
                     'https://wa.me/593000000000', 'https://maps.example.com/lugar', 'Horario de prueba'):
            self.assertContains(response, text)

class ContactAdminTests(TestCase):
    def setUp(self):
        self.client.force_login(get_user_model().objects.create_superuser('admin-e', 'e@example.com', 'x'))
    def test_recipient_is_editable_from_admin(self):
        reason = ContactReason.objects.create(name='Productos', order=1)
        url = reverse('admin:contacto_contactreason_change', args=[reason.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertIn('recipient_email', response.context['adminform'].form.fields)
        response = self.client.post(url, {'name': 'Productos', 'recipient_email': 'ventas@example.com',
                                          'order': 1, 'is_active': 'on', '_save': 'Guardar'})
        self.assertEqual(response.status_code, 302)
        reason.refresh_from_db()
        self.assertEqual(reason.recipient_email, 'ventas@example.com')
    def test_contact_email_settings_are_editable(self):
        config = SiteConfiguration.objects.create(company_name='Empresa', logo='site/l.png',
            short_description='x', whatsapp_number='+593 99 000 0000', copyright_text='c')
        response = self.client.get(reverse('admin:core_siteconfiguration_change', args=[config.pk]))
        self.assertEqual(response.status_code, 200)
        fields = response.context['adminform'].form.fields
        for name in ('contact_email_enabled', 'contact_sender_name', 'contact_recipient_email',
                     'contact_extra_recipients', 'contact_subject_prefix'):
            self.assertIn(name, fields)
        self.assertNotIn('contact_smtp_sender', fields)
        self.assertNotIn('EMAIL_HOST_PASSWORD', fields)
    def test_old_inbox_routes_are_unavailable(self):
        for path in ('/buzon/', '/buzon/login/'):
            self.assertEqual(self.client.get(path).status_code, 404)
    def test_other_changelists(self):
        for name in ('actualidad_postcategory', 'actualidad_post', 'contacto_contactreason'):
            with self.subTest(name=name):
                self.assertEqual(self.client.get(reverse(f'admin:{name}_changelist')).status_code, 200)
                self.assertEqual(self.client.get(reverse(f'admin:{name}_add')).status_code, 200)
