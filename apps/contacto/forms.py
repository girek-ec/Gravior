import re
from types import SimpleNamespace
from django import forms
from apps.core.validators import validate_phone
from .models import ContactReason
CONTROL_CHARS = re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]')
SINGLE_LINE_FIELDS = ('name', 'company', 'position', 'city', 'phone', 'whatsapp')
class ContactForm(forms.Form):
    """Formulario público sin almacenamiento en la base de datos."""
    name = forms.CharField(label='Nombre', max_length=120, error_messages={'required': 'Escribe tu nombre.'})
    company = forms.CharField(label='Empresa', max_length=150, required=False)
    position = forms.CharField(label='Cargo', max_length=120, required=False)
    city = forms.CharField(label='Ciudad', max_length=100, required=False)
    email = forms.EmailField(label='Correo', max_length=254, error_messages={'required': 'Escribe tu correo electrónico.', 'invalid': 'Escribe un correo electrónico válido.'})
    phone = forms.CharField(label='Teléfono', max_length=30, required=False, validators=[validate_phone])
    whatsapp = forms.CharField(label='WhatsApp', max_length=30, required=False, validators=[validate_phone])
    reason = forms.ModelChoiceField(label='Motivo', queryset=ContactReason.objects.none(), required=False, empty_label='Motivo de la consulta')
    message = forms.CharField(label='Consulta', max_length=3000, widget=forms.Textarea, error_messages={'required': 'Cuéntanos tu consulta.'})
    privacy_accepted = forms.BooleanField(label='Acepto el tratamiento de mis datos', required=True, error_messages={'required': 'Debes aceptar el tratamiento de tus datos para enviar el mensaje.'})
    website = forms.CharField(required=False, label='Sitio web')
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['reason'].queryset = ContactReason.objects.filter(is_active=True)
    def is_spam(self):
        return bool(self.data.get('website'))
    def clean(self):
        cleaned = super().clean()
        for field in SINGLE_LINE_FIELDS:
            value = cleaned.get(field)
            if value:
                cleaned[field] = ' '.join(CONTROL_CHARS.sub('', value).split())
        if 'name' in cleaned and not cleaned['name']:
            self.add_error('name', 'Escribe tu nombre.')
        message = cleaned.get('message')
        if message:
            message = CONTROL_CHARS.sub('', message).strip()
            if len(message) < 10:
                self.add_error('message', 'La consulta es demasiado corta (mínimo 10 caracteres).')
            else:
                cleaned['message'] = message
        return cleaned
    def get_message(self):
        """Objeto temporal compatible con el servicio SMTP existente."""
        if not self.is_valid():
            raise ValueError('El formulario no es válido.')
        data = {key: value for key, value in self.cleaned_data.items() if key != 'website'}
        reason = data['reason']
        return SimpleNamespace(**data, reason_id=reason.pk if reason is not None else None)
