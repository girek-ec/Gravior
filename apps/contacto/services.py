"""Envío directo de consultas por SMTP y límite de envíos por IP."""
import logging
import re
from email.utils import formataddr
from uuid import uuid4
from django.conf import settings
from django.core.cache import cache
from django.core.mail import EmailMultiAlternatives
from django.core.validators import validate_email
from django.template.loader import render_to_string
from django.utils import timezone
from apps.core.models import SiteConfiguration

logger = logging.getLogger(__name__)

def client_ip(request):
    """REMOTE_ADDR debe representar al cliente mediante un proxy de confianza."""
    return request.META.get('REMOTE_ADDR', '') or 'desconocida'

def rate_limit_exceeded(request):
    limit = getattr(settings, 'CONTACT_RATE_LIMIT', 5)
    window = getattr(settings, 'CONTACT_RATE_WINDOW', 3600)
    key = f'contacto:envios:{client_ip(request)}'
    cache.add(key, 0, timeout=window)
    try:
        attempts = cache.incr(key)
    except ValueError:
        cache.set(key, 1, timeout=window)
        attempts = 1
    return attempts > limit

def notification_recipients(message, config):
    """El motivo sustituye al destinatario principal; los adicionales son copias."""
    specific = message.reason.recipient_email if message.reason_id else ''
    if message.reason_id and not message.reason.is_active:
        specific = ''
    primary = (specific.strip() or config.contact_recipient_email.strip()
               or getattr(settings, 'CONTACT_RECIPIENT_EMAIL', '').strip())
    if not primary:
        raise ValueError('No hay destinatario principal configurado.')
    validate_email(primary)
    seen = {primary.casefold()}
    copies = []
    for address in re.split(r'[,;\r\n]+', config.contact_extra_recipients or ''):
        address = address.strip()
        if not address or address.casefold() in seen:
            continue
        validate_email(address)
        copies.append(address)
        seen.add(address.casefold())
    return primary, copies

def notify_new_message(message, request=None):
    """Envía una consulta validada sin guardarla ni depender del buzón anterior."""
    reference = uuid4().hex
    try:
        config = SiteConfiguration.get_current()
        if not config or not config.contact_email_enabled:
            logger.warning('contacto referencia=%s estado=deshabilitado', reference)
            return False
        if settings.EMAIL_BACKEND != 'django.core.mail.backends.smtp.EmailBackend':
            raise ValueError('El backend SMTP no está habilitado.')
        sender = settings.EMAIL_HOST_USER.strip()
        validate_email(sender)
        if settings.DEFAULT_FROM_EMAIL.strip().casefold() != sender.casefold():
            raise ValueError('El remitente no coincide con la cuenta SMTP.')
        if not settings.EMAIL_HOST_PASSWORD:
            raise ValueError('Falta la contraseña SMTP.')
        validate_email(message.email)
        primary, copies = notification_recipients(message, config)
        sender_name = ' '.join(config.contact_sender_name.split()) or 'GRAVIOR - Sitio web'
        prefix = ' '.join(config.contact_subject_prefix.split())
        subject = f'{prefix} Nueva solicitud de contacto'.strip()
        date = timezone.localtime().strftime('%d/%m/%Y %H:%M')
        details = [
            ('Nombre y apellido', message.name),
            ('Empresa', message.company or '—'),
            ('Cargo', message.position or '—'),
            ('Ciudad', message.city or '—'),
            ('Correo electrónico', message.email),
            ('Teléfono', message.phone or '—'),
            ('WhatsApp', message.whatsapp or '—'),
            ('Motivo de consulta', str(message.reason) if message.reason_id else 'No especificado'),
            ('Tratamiento de datos', 'Aceptado' if message.privacy_accepted else 'No aceptado'),
        ]
        context = {'details': details, 'consultation': message.message, 'reference': reference, 'date': date}
        body = '\n'.join([
            'GRAVIOR | Nueva solicitud de contacto',
            f'Fecha: {date}', f'Referencia: {reference}', '',
            *(f'{label}: {value}' for label, value in details), '',
            'Consulta:', message.message, '',
            'Responda a este correo para contactar directamente al solicitante.',
            'Mensaje generado desde el sitio web de GRAVIOR.',
        ])
        html = render_to_string('gravior/emails/contact_notification.html', context)
        email = EmailMultiAlternatives(subject=subject, body=body,
            from_email=formataddr((sender_name, sender)), to=[primary], bcc=copies,
            reply_to=[message.email])
        email.attach_alternative(html, 'text/html')
        if email.send(fail_silently=False) != 1:
            logger.error('contacto referencia=%s estado=no_aceptado', reference)
            return False
    except Exception as exc:
        # No registrar datos personales, credenciales ni respuestas SMTP completas.
        logger.error('contacto referencia=%s estado=error tipo=%s', reference, type(exc).__name__)
        return False
    logger.info('contacto referencia=%s estado=aceptado_smtp', reference)
    return True
