"""Contexto único para equipo: personas reales, ordenadas y autorizadas."""
from .models import TeamMember, TeamPage


def public_team_context():
    members = list(TeamMember.objects.filter(is_active=True, show_in_team=True).order_by('-is_team_lead', 'order', 'pk'))
    return {
        'team_page': TeamPage.get_current(),
        'team_members': members,
        'lead_member': members[0] if members else None,
        'other_members': members[1:] if members else [],
    }
