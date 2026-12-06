"""CO-02 | Resuelve datos institucionales y responsables autorizados."""
import re
from types import SimpleNamespace
from .models import TeamDepartment


def department_queryset():
    return TeamDepartment.objects.select_related('responsible', 'corporate_email').order_by('order', 'pk')


def resolve_department(department, config):
    member = department.responsible
    if not (member and member.is_active and member.show_in_contact and member.department_id == department.pk):
        member = None
    general = department.slug == 'informacion'
    email = department.corporate_email
    institutional_email = email.email if email and email.is_active else ''
    phone = department.phone or (config.phone if general and config else '')
    whatsapp = department.whatsapp or (config.whatsapp_number if general and config else '')
    email_value = institutional_email or (config.main_email if general and config else '')
    photo = department.photo
    if member:
        if member.contact_show_email and member.email:
            email_value = member.email
        if member.contact_show_phone and member.phone:
            phone = member.phone
        if member.contact_show_whatsapp and member.whatsapp:
            whatsapp = member.whatsapp
        photo = member.contact_photo or photo
    phone = (phone or '').strip() if department.show_phone else ''
    digits = re.sub(r'\D', '', phone)
    return SimpleNamespace(
        department=department.slug, name=department.name, heading=department.heading or department.name,
        description=department.description, tab_image=photo,
        email=email_value if department.show_email else '', phone=phone if digits else '',
        phone_link=(('+' if phone.startswith('+') else '') + digits) if digits else '',
        whatsapp_number=whatsapp or '', show_whatsapp=department.show_whatsapp,
        whatsapp_message=department.whatsapp_message or (config.whatsapp_message if general and config else ''),
    )


def public_contact_tabs():
    """CO-02: solo integrantes autorizados; sin datos históricos como respaldo."""
    from django.db.models import Prefetch
    from .models import TeamMember
    members = TeamMember.objects.filter(is_active=True, show_in_contact=True).order_by('order', 'pk')
    departments = department_queryset().filter(is_active=True, show_in_contact=True).prefetch_related(
        Prefetch('members', queryset=members, to_attr='public_contact_members'))
    tabs = []
    for department in departments:
        contacts = []
        # El responsable principal, si está habilitado, aparece primero. No es obligatorio.
        for member in sorted(department.public_contact_members, key=lambda m: m.pk != department.responsible_id):
            phone = (member.phone or '').strip() if department.show_phone and member.contact_show_phone else ''
            digits = re.sub(r'\D', '', phone)
            contacts.append(SimpleNamespace(
                department=department.slug, name=member.name, position=member.position,
                department_name=department.name, description=member.short_bio,
                tab_image=member.contact_image, crop_style=member.contact_crop_style,
                email=member.email if department.show_email and member.contact_show_email else '',
                phone=phone if digits else '', phone_link=(('+' if phone.startswith('+') else '') + digits) if digits else '',
                whatsapp_number=member.whatsapp if department.show_whatsapp and member.contact_show_whatsapp else '',
                show_whatsapp=department.show_whatsapp and member.contact_show_whatsapp,
                whatsapp_message=department.whatsapp_message,
            ))
        if contacts:
            tabs.append(SimpleNamespace(name=department.name, contacts=contacts))
    return tabs
