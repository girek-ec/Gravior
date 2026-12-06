from django.contrib.admin import AdminSite
from django.contrib.auth import get_user_model
from django.test import RequestFactory, TestCase
from django.urls import reverse

from apps.core.models import CallToAction
from .admin import HomePageContentAdmin, PROCESS_CTA_FIELDS
from .models import HomePageContent, ProcessStep


class PublicacionProcesoTests(TestCase):
    def setUp(self):
        # Utilizar la ficha real que consulta HomeView, no crear un segundo singleton.
        self.home = HomePageContent.get_current()
        if self.home is None:
            self.home = HomePageContent.objects.create()
        self.home.show_process_section = True
        self.home.save(update_fields=['show_process_section'])
        # Aislar las etapas de prueba de posibles datos de migraciones.
        ProcessStep.objects.filter(is_active=True).update(is_active=False)
        self.cta = CallToAction.objects.create(code='home_process', title='Título del proceso',
            text='Texto conservado', button_text='Consultar', button_url='/contacto/', is_active=True)
        self.step = ProcessStep.objects.create(number='01', title='Etapa de prueba', description='Descripción', is_active=True)

    def test_publicacion_general_y_etapas(self):
        response = self.client.get('/')
        self.assertEqual(response.context['home_sections'].pk, self.home.pk)
        self.assertContains(response, 'id="gravior-inicio-07"')
        self.assertContains(response, self.cta.title)
        self.home.show_process_section = False
        self.home.save(update_fields=['show_process_section'])
        response = self.client.get('/')
        self.assertEqual(response.context['home_sections'].pk, self.home.pk)
        self.assertFalse(response.context['home_sections'].show_process_section)
        self.assertFalse(list(response.context['process_steps']))
        self.assertNotContains(response, 'id="gravior-inicio-07"')
        self.home.show_process_section = True
        self.home.save(update_fields=['show_process_section'])
        self.assertContains(self.client.get('/'), 'id="gravior-inicio-07"')
        self.step.is_active = False
        self.step.save(update_fields=['is_active'])
        response = self.client.get('/')
        self.assertFalse(list(response.context['process_steps']))
        self.assertNotContains(response, 'id="gravior-inicio-07"')

    def test_cta_inactivo_no_oculta_etapas(self):
        self.cta.is_active = False
        self.cta.save()
        response = self.client.get('/')
        self.assertContains(response, 'id="gravior-inicio-07"')
        self.assertContains(response, self.step.title)
        self.assertNotContains(response, self.cta.title)

    def test_formulario_edita_mismo_cta_y_conserva_otros_campos(self):
        user = get_user_model().objects.create_superuser(username='admin_in07', email='admin@example.com', password='test-password')
        request = RequestFactory().post('/')
        request.user = user
        model_admin = HomePageContentAdmin(HomePageContent, AdminSite())
        form_class = model_admin.get_form(request, self.home, change=True, fields=('show_process_section', *PROCESS_CTA_FIELDS))
        self.assertEqual(form_class(instance=self.home).initial['process_cta_title'], self.cta.title)
        data = {'show_process_section': True, 'process_cta_title': 'Nuevo título',
                'process_cta_button_text': 'Solicitar información', 'process_cta_button_url': '/contacto/',
                'process_cta_active': True}
        form = form_class(data=data, instance=self.home)
        self.assertTrue(form.is_valid(), form.errors)
        model_admin.save_model(request, form.save(commit=False), form, change=True)
        self.cta.refresh_from_db()
        self.assertEqual(self.cta.title, 'Nuevo título')
        self.assertEqual(self.cta.text, 'Texto conservado')
        self.assertEqual(CallToAction.objects.filter(code='home_process').count(), 1)
        self.client.force_login(user)
        response = self.client.get(reverse('admin:inicio_homepagecontent_change', args=[self.home.pk]))
        self.assertContains(response, 'id_process_cta_title')
        self.assertContains(response, 'Nuevo título')
