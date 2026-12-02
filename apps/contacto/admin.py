from django.contrib import admin
from .models import ContactReason
@admin.register(ContactReason)
class ContactReasonAdmin(admin.ModelAdmin):
    list_display = ('name', 'recipient_email', 'order', 'is_active')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name', 'recipient_email')
from . import admin_page  # GRAVIOR_CONTACTO_ADMIN_V1
