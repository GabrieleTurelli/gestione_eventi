from django.shortcuts import render, get_object_or_404
from django.views.decorators.http import require_GET 
from django.contrib.auth.decorators import login_required
from gestione_eventi.models import User

@require_GET
@login_required
def user_detail(request, user_id):
    user = get_object_or_404(User, id=user_id)
    registrations = user.user_registrations.select_related('event').order_by('-event__start_timestamp')
    organizations = user.memberships.select_related('organization').order_by('-organization__name')
    return render(request, "user/detail.html", {
        "target_user": user,
        "registrations": registrations,
        "organizations": organizations,
    })
