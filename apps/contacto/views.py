import logging
from urllib.parse import quote

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.core.exceptions import PermissionDenied
from django.db.models import Q, Count
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import DetailView, FormView, ListView

from apps.core.models import CorporateEmail, SiteConfiguration

from .forms import ContactForm
from .models import ContactMessage, ContactReason
from .services import notify_new_message, rate_limit_exceeded

logger = logging.getLogger(__name__)

SUCCESS_MESSAGE = 'Gracias por escribirnos. Recibimos tu mensaje y te contactaremos pronto.'
RATE_LIMIT_MESSAGE = 'Recibimos varios mensajes desde tu conexión. Intenta nuevamente más tarde o escríbenos por WhatsApp.'

def normalize_whatsapp_number(value):
    digits = ''.join(ch for ch in (value or '') if ch.isdigit())

    if not digits:
        return ''

    # Formato internacional con 00: 00593991234567 -> 593991234567
    if digits.startswith('00'):
        digits = digits[2:]

    # Caso incorrecto frecuente: +593 0991234567 -> 593991234567
    if digits.startswith('5930'):
        digits = '593' + digits[4:]

    # Número ecuatoriano local: 0991234567 -> 593991234567
    elif digits.startswith('0'):
        digits = '593' + digits[1:]

    # Número móvil sin cero: 991234567 -> 593991234567
    elif len(digits) == 9 and digits.startswith('9'):
        digits = '593' + digits

    return digits

class ContactView(FormView):
    template_name = 'gravior/contacto.html'
    form_class = ContactForm

    def get_success_url(self):
        return reverse('contacto:index') + '#contact-form'

    def post(self, request, *args, **kwargs):
        form = self.get_form()
        if rate_limit_exceeded(request):
            form.add_error(None, RATE_LIMIT_MESSAGE)
            return self.form_invalid(form)
        if form.is_spam():
            # Se responde como si se hubiera enviado, sin guardar ni avisar.
            logger.info('Mensaje de contacto descartado por el campo trampa.')
            messages.success(request, SUCCESS_MESSAGE)
            return redirect(self.get_success_url())
        if form.is_valid():
            return self.form_valid(form)
        return self.form_invalid(form)

    def form_valid(self, form):
        message = form.save()
        notify_new_message(message, self.request)
        messages.success(self.request, SUCCESS_MESSAGE)
        return redirect(self.get_success_url())

    def form_invalid(self, form):
        messages.error(self.request, 'Revisa los campos marcados para enviar tu mensaje.')
        return super().form_invalid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        config = SiteConfiguration.get_current()
        channels = list(CorporateEmail.objects.filter(is_active=True))
        if not channels and config and config.main_email:
            channels = [CorporateEmail(label=config.company_name, email=config.main_email)]
        context['contact_channels'] = channels
        return context

class StaffRequiredMixin(LoginRequiredMixin):
    """Restringe el buzón a usuarios internos con is_staff=True."""

    login_url = reverse_lazy('contacto:buzon_login')

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated and not request.user.is_staff:
            raise PermissionDenied
        return super().dispatch(request, *args, **kwargs)


class BuzonLoginView(LoginView):
    template_name = 'gravior/buzon/login.html'
    redirect_authenticated_user = True

    def get_success_url(self):
        return self.get_redirect_url() or reverse('contacto:buzon')


class BuzonLogoutView(LogoutView):
    next_page = reverse_lazy('contacto:buzon_login')


class BuzonInboxView(StaffRequiredMixin, ListView):
    template_name = 'gravior/buzon/inbox.html'
    context_object_name = 'contact_messages'
    paginate_by = 15

    def get_queryset(self):
        queryset = ContactMessage.objects.select_related('reason').all()
        self.status = self.request.GET.get('estado', 'entrada')
        self.search = self.request.GET.get('q', '').strip()
        self.reason = self.request.GET.get('motivo', '').strip()

        if self.status == 'no-leidos':
            queryset = queryset.filter(is_archived=False, is_read=False)
        elif self.status == 'respondidos':
            queryset = queryset.filter(is_archived=False, is_answered=True)
        elif self.status == 'archivados':
            queryset = queryset.filter(is_archived=True)
        elif self.status == 'todos':
            pass
        else:
            self.status = 'entrada'
            queryset = queryset.filter(is_archived=False)

        if self.search:
            queryset = queryset.filter(
                Q(name__icontains=self.search)
                | Q(company__icontains=self.search)
                | Q(email__icontains=self.search)
                | Q(phone__icontains=self.search)
                | Q(whatsapp__icontains=self.search)
                | Q(city__icontains=self.search)
                | Q(message__icontains=self.search)
            )
        if self.reason.isdigit():
            queryset = queryset.filter(reason_id=int(self.reason))

        return queryset.order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        counts = ContactMessage.objects.aggregate(
            inbox_count=Count('pk', filter=Q(is_archived=False)),
            unread_count=Count('pk', filter=Q(is_archived=False, is_read=False)),
            answered_count=Count('pk', filter=Q(is_archived=False, is_answered=True)),
            archived_count=Count('pk', filter=Q(is_archived=True)),
            total_count=Count('pk'),
        )
        params = self.request.GET.copy()
        params.pop('page', None)
        context.update(
            status=self.status,
            search=self.search,
            selected_reason=self.reason,
            reasons=ContactReason.objects.filter(is_active=True).order_by('order', 'pk'),
            pagination_query=f'&{params.urlencode()}' if params else '',
            **counts,
        )
        return context


class BuzonMessageDetailView(StaffRequiredMixin, DetailView):
    model = ContactMessage
    template_name = 'gravior/buzon/detail.html'
    context_object_name = 'contact_message'

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        if not obj.is_read:
            ContactMessage.objects.filter(pk=obj.pk).update(is_read=True)
            obj.is_read = True
        return obj

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Usa primero WhatsApp; si está vacío, usa teléfono como respaldo.
        raw_number = self.object.whatsapp or self.object.phone or ''
        whatsapp_number = normalize_whatsapp_number(raw_number)

        # Usa solamente el primer nombre para que el mensaje sea más natural.
        first_name = self.object.name.strip().split()[0] if self.object.name else 'cliente'

        # Motivo de consulta.
        reason = self.object.reason.name if self.object.reason else 'su consulta'

        message = (
            f"Hola {first_name}, mucho gusto. Le saluda el equipo de GRAVIOR.\n\n"
            f"Hemos recibido su consulta sobre {reason} a través de nuestro sitio web "
            f"y nos comunicamos para brindarle la información correspondiente.\n\n"
            f"Quedamos atentos para ayudarle."
        )

        if whatsapp_number:
            encoded_message = quote(message, safe='')
            context['whatsapp_url'] = (
                f'https://wa.me/{whatsapp_number}?text={encoded_message}'
            )
        else:
            context['whatsapp_url'] = ''

        context['whatsapp_number'] = whatsapp_number

        return context



class BuzonMessageActionView(StaffRequiredMixin, View):
    allowed_actions = {'read', 'unread', 'answered', 'pending', 'archive', 'restore'}

    def post(self, request, pk, *args, **kwargs):
        contact_message = get_object_or_404(ContactMessage, pk=pk)
        action = request.POST.get('action', '')
        if action not in self.allowed_actions:
            messages.error(request, 'La acción solicitada no es válida.')
            return redirect('contacto:buzon_detail', pk=contact_message.pk)

        if action == 'read':
            contact_message.is_read = True
            label = 'Mensaje marcado como leído.'
        elif action == 'unread':
            contact_message.is_read = False
            label = 'Mensaje marcado como no leído.'
        elif action == 'answered':
            contact_message.is_read = True
            contact_message.is_answered = True
            label = 'Mensaje marcado como respondido.'
        elif action == 'pending':
            contact_message.is_answered = False
            label = 'Mensaje marcado como pendiente.'
        elif action == 'archive':
            contact_message.is_archived = True
            label = 'Mensaje archivado.'
        else:
            contact_message.is_archived = False
            label = 'Mensaje restaurado a la bandeja de entrada.'

        contact_message.save(update_fields=['is_read', 'is_answered', 'is_archived', 'updated_at'])
        messages.success(request, label)
        return redirect('contacto:buzon_detail', pk=contact_message.pk)
