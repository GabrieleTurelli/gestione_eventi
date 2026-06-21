from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_GET, require_POST, require_http_methods 
from django.shortcuts import render 
from django.contrib import messages
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from django.core.exceptions import ValidationError

from gestione_eventi.models import (
    Organization,
    OrganizationOwnership,
    Registration,
    Event,
    User,
    EventPic,
    EventNote,
    Invitation
)


def _get_organization(organization_id):
    return get_object_or_404(Organization, id=organization_id)

def _get_membership(organization, user):
    return organization.memberships.filter(user=user).first()

def _has_permissions(membership, organization, allowed_roles):
    return membership and membership.role in allowed_roles

def _get_org_and_check_permission(request, organization_id, allowed_roles, error_message):
    organization = _get_organization(organization_id)
    membership = _get_membership(organization, request.user)
    if not _has_permissions(membership, organization, allowed_roles):
        messages.error(request, error_message)
        return organization, membership, redirect("organization_dashboard", organization_id=organization_id)
    return organization, membership, None

def _parse_datetime_aware(dt_str):
    if not dt_str:
        return None
    dt = parse_datetime(dt_str)
    if dt and timezone.is_naive(dt):
        return timezone.make_aware(dt)
    return dt


# GESTIONE ORGANIZZAZIONE

@require_http_methods(["GET", "POST"])
@login_required
def create_organization(request):
    user = request.user
    if request.method == "POST":
        form = request.POST
        organization = Organization(
            name=form.get("name", "").strip(),
            email=form.get("email", "").strip(),
            phone=form.get("phone", "").strip(),
            description=form.get("description", "").strip(),
            address=form.get("address", "").strip(),
        )
        try:
            organization.full_clean()
            organization.save()
            OrganizationOwnership.objects.create(
                user=user,
                organization=organization,
                role=OrganizationOwnership.RoleChoices.ADMIN.value
            )
            messages.success(request, f"Organizzazione {organization.name} creata con successo")
            return redirect("organization_dashboard", organization_id=organization.id)
        except ValidationError as e:
            if hasattr(e, 'message_dict'):
                for field, errors in e.message_dict.items():
                    for error in errors:
                        messages.error(request, f"{field.capitalize()}: {error}")
            else:
                for error in e.messages:
                    messages.error(request, error)
        except Exception as e:
            messages.error(request, f"Errore nella creazione dell'organizzazione: {e}")

    return render(request, "org/create.html")

@require_http_methods(["GET", "POST"])
@login_required
def edit_organization(request, organization_id):
    organization, membership, permission_redirect = _get_org_and_check_permission(
        request, 
        organization_id, 
        [OrganizationOwnership.RoleChoices.ADMIN.value], 
        "Solo gli admin possono modificare l'organizzazione"
    )
    if permission_redirect:
        return permission_redirect

    if request.method == "POST":
        form = request.POST
        organization.name = form.get("name", "").strip()
        organization.description = form.get("description", "").strip()
        organization.email = form.get("email", "").strip()
        organization.phone = form.get("phone", "").strip()
        organization.address = form.get("address", "").strip()

        try:
            organization.full_clean()
            organization.save()
            messages.success(request, "Organizzazione aggiornata")
            return redirect("organization_dashboard", organization_id=organization_id)
        except (Exception, ValidationError) as e:
            messages.error(request, f"Errore nell'aggiornamento: {e}")

    return render(request, "org/edit_organization.html", {
        "organization": organization,
        "is_admin": True,
        "membership": membership,
    })

@require_GET
@login_required
def organization_dashboard(request, organization_id):
    organization = get_object_or_404(Organization, id=organization_id)
    membership = organization.memberships.filter(user=request.user).first()

    if not membership:
        messages.error(request, "Non fai parte di questa organizzazione.")
        return redirect("event_list")

    active_events_count = organization.events.filter(
        status__in=[Event.EventStatusChoices.UPCOMING.value, Event.EventStatusChoices.ONGOING.value]
    ).count()
    total_registrations = Registration.objects.filter(event__organization=organization).count()
    events = organization.events.order_by("-start_timestamp")

    return render(request, "org/dashboard.html", {
        "organization": organization,
        "membership": membership,
        "user_role": membership.get_role_display(),
        "is_admin": membership.role == OrganizationOwnership.RoleChoices.ADMIN.value,
        "is_manager": membership.role in (OrganizationOwnership.RoleChoices.ADMIN.value, OrganizationOwnership.RoleChoices.MANAGER.value),
        "active_events_count": active_events_count,
        "total_registrations": total_registrations,
        "events": events,
    })

@require_GET
@login_required
def organization_detail(request, organization_id):
    organization = get_object_or_404(Organization, id=organization_id)
    events = organization.events.all().order_by("-start_timestamp")
    membership = _get_membership(organization, request.user)
    return render(request, "org/detail.html", {
        "organization": organization,
        "events": events,
        "membership": membership,
    })


# GESTIONE EVENTI
@require_http_methods(["GET", "POST"])
@login_required
def create_event(request, organization_id):
    organization, membership, permission_redirect = _get_org_and_check_permission(
        request, 
        organization_id, 
        [OrganizationOwnership.RoleChoices.ADMIN.value], 
        "Solo gli admin possono creare un evento"
    )
    if permission_redirect:
        return permission_redirect

    if request.method == "POST":
        form = request.POST  
        images = request.FILES.getlist('images')

        if len(images) > 3:
            messages.error(request, "Puoi caricare al massimo 3 immagini.")
            return render(request, "org/event_form.html", {
                "organization": organization,
                "is_admin": True,
                "membership": membership,
                "form_title": "Crea evento",
                "event": form,
            })

        start_timestamp = _parse_datetime_aware(form.get("start_timestamp"))
        end_timestamp = _parse_datetime_aware(form.get("end_timestamp"))
        registration_deadline = _parse_datetime_aware(form.get("registration_deadline"))

        if not start_timestamp or not end_timestamp or not registration_deadline:
            messages.error(request, "Formato data non valido.")
            return render(request, "org/event_form.html", {
                "organization": organization,
                "is_admin": True,
                "membership": membership,
                "form_title": "Crea evento",
                "event": form,
            })

        if start_timestamp < timezone.now():
            messages.error(request, "La data di inizio dell'evento non può essere nel passato.")
            return render(request, "org/event_form.html", {
                "organization": organization,
                "is_admin": True,
                "membership": membership,
                "form_title": "Crea evento",
                "event": form,
            })
        if registration_deadline < timezone.now():
            messages.error(request, "La data di scadenza delle iscrizioni non può essere nel passato.")
            return render(request, "org/event_form.html", {
                "organization": organization,
                "is_admin": True,
                "membership": membership,
                "form_title": "Crea evento",
                "event": form,
            })
        if start_timestamp >= end_timestamp:
            messages.error(request, "La data di inizio deve essere precedente alla data di fine.")
            return render(request, "org/event_form.html", {
                "organization": organization,
                "is_admin": True,
                "membership": membership,
                "form_title": "Crea evento",
                "event": form,
            })
        if registration_deadline >= start_timestamp:
            messages.error(request, "La data di scadenza delle iscrizioni deve essere precedente alla data di inizio dell'evento.")
            return render(request, "org/event_form.html", {
                "organization": organization,
                "is_admin": True,
                "membership": membership,
                "form_title": "Crea evento",
                "event": form,
            })

        try:
            event = Event.objects.create(
                title=form["title"],
                description=form["description"],
                location=form["location"],
                max_partecipants=int(form["max_partecipants"]),
                price=form["price"],
                start_timestamp=start_timestamp,
                end_timestamp=end_timestamp,
                registration_deadline=registration_deadline,
                event_type=form["event_type"],
                organization=organization,
            )
            for image in images:
                EventPic.objects.create(
                    event=event,
                    image=image
                )

            messages.success(request, f"Evento {event.title} creato")
            return redirect("organization_dashboard", organization_id=organization_id)
        except Exception as e:
            messages.error(request, f"Errore nella creazione dell'evento: {e}")

    return render(request, "org/event_form.html", {
        "organization": organization,
        "is_admin": True,
        "membership": membership,
        "form_title": "Crea evento",
        "event": request.POST if request.method == "POST" else None, 
    })

@require_http_methods(["GET", "POST"])
@login_required
def edit_event(request, organization_id, event_id):
    organization, membership, permission_redirect = _get_org_and_check_permission(
        request, 
        organization_id, 
        [OrganizationOwnership.RoleChoices.ADMIN.value, OrganizationOwnership.RoleChoices.MANAGER.value], 
        "Solo gli admin e manager possono modificare un evento"
    )
    if permission_redirect:
        return permission_redirect

    event = get_object_or_404(Event, id=event_id, organization=organization)

    if request.method == "POST":
        form = request.POST
        try:
            delete_image_ids = form.getlist("delete_images")
            new_images = request.FILES.getlist("images")

            existing_count = event.event_pics.count()
            remaining_count = existing_count - len(delete_image_ids)
            total_after = remaining_count + len(new_images)

            if total_after > 3:
                raise ValueError("Un evento non può avere più di 3 immagini in totale.")

            event.title = form["title"]
            event.description = form["description"]
            event.location = form["location"]
            event.max_partecipants = int(form["max_partecipants"])
            event.price = form["price"]
            event.start_timestamp = _parse_datetime_aware(form["start_timestamp"])
            event.end_timestamp = _parse_datetime_aware(form["end_timestamp"])
            event.registration_deadline = _parse_datetime_aware(form["registration_deadline"])
            event.event_type = form["event_type"]
            event.status = form["status"]
            event.full_clean()
            event.save()

            if delete_image_ids:
                EventPic.objects.filter(id__in=delete_image_ids, event=event).delete()

            for image in new_images:
                EventPic.objects.create(event=event, image=image)

            messages.success(request, f"Evento {event.title} aggiornato")
            return redirect("organization_dashboard", organization_id=organization_id)
       
        except (Exception, ValidationError) as e:
            messages.error(request, f"Errore nel salvataggio: {e}")

    return render(request, "org/event_form.html", {
        "organization": organization,
        "is_admin": membership.role == OrganizationOwnership.RoleChoices.ADMIN.value,
        "membership": membership,
        "form_title": "Modifica evento",
        "event": event if request.method == "GET" else request.POST,
    })

@require_POST
@login_required
def delete_event(request, organization_id, event_id):
    organization, membership, permission_redirect = _get_org_and_check_permission(
        request, 
        organization_id, 
        [OrganizationOwnership.RoleChoices.ADMIN.value], 
        "Solo gli admin possono eliminare un evento"
    )
    if permission_redirect:
        return permission_redirect

    event = get_object_or_404(Event, id=event_id, organization=organization)
    title = event.title
    event.delete()
    messages.success(request, f"Evento {title} eliminato")
    return redirect('organization_dashboard', organization_id=organization_id)


# GESTIONE MEMBRI

@require_POST
@login_required
def update_member_role(request, organization_id, membership_id):
    organization, membership, permission_redirect = _get_org_and_check_permission(
        request, 
        organization_id, 
        [OrganizationOwnership.RoleChoices.ADMIN.value], 
        "Solo gli admin possono modificare i ruoli dei membri"
    )
    if permission_redirect:
        return permission_redirect

    target = get_object_or_404(OrganizationOwnership, id=membership_id, organization=organization)

    if target.user == request.user:
        messages.error(request, 'Non puoi modificare il tuo stesso ruolo')
        return redirect('organization_dashboard', organization_id=organization_id)

    new_role = request.POST.get('role', '')
    if new_role in dict(OrganizationOwnership.RoleChoices.choices):
        target.role = new_role
        target.save()
        messages.success(request, f'Ruolo di {target.user.username} aggiornato a {target.get_role_display()}')
    else:
        messages.error(request, 'Ruolo non valido.')

    return redirect('organization_dashboard', organization_id=organization_id)

@require_POST
@login_required
def remove_member(request, organization_id, membership_id):
    organization, membership, permission_redirect = _get_org_and_check_permission(
        request, 
        organization_id, 
        [OrganizationOwnership.RoleChoices.ADMIN.value], 
        "Solo gli admin possono rimuovere membri"
    )
    if permission_redirect:
        return permission_redirect

    target = get_object_or_404(OrganizationOwnership, id=membership_id, organization=organization)

    if target.user == request.user:
        messages.error(request, 'Non puoi rimuovere te stesso')
        return redirect('organization_dashboard', organization_id=organization_id)

    username = target.user.username
    target.delete()
    messages.success(request, f'{username} rimosso dall\'organizzazione')
    return redirect('organization_dashboard', organization_id=organization_id)

@require_POST
@login_required
def add_member(request, organization_id):
    organization, membership, permission_redirect = _get_org_and_check_permission(
        request, 
        organization_id, 
        [OrganizationOwnership.RoleChoices.ADMIN.value], 
        "Solo gli admin possono aggiungere membri"
    )
    if permission_redirect:
        return permission_redirect

    email = request.POST.get('email', '').strip()

    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        messages.error(request, f'Nessun utente registrato con email "{email}"')
        return redirect('organization_dashboard', organization_id=organization_id)

    if organization.memberships.filter(user=user).exists():
        messages.error(request, f'{user.username} fa già parte di questa organizzazione')
        return redirect('organization_dashboard', organization_id=organization_id)

    if Invitation.objects.filter(organization=organization, invited_user=user, status=Invitation.InvitationStatusChoices.PENDING).exists():
        messages.error(request, f"C'è già un invito in attesa per {user.username}.")
        return redirect('organization_dashboard', organization_id=organization_id)

    Invitation.objects.create(
        role='member',
        organization=organization,
        invited_user=user,
    )
    messages.success(request, f"Invito inviato a {user.username} ({email}). In attesa di accettazioe")
    return redirect('organization_dashboard', organization_id=organization_id)


#  NOTE EVENTO

@require_POST
@login_required
def add_note(request, organization_id, event_id):
    organization, membership, permission_redirect = _get_org_and_check_permission(
        request, 
        organization_id, 
        [OrganizationOwnership.RoleChoices.ADMIN.value, OrganizationOwnership.RoleChoices.MANAGER.value], 
        'Non hai i permessi per aggiungere note'
    )
    if permission_redirect:
        return permission_redirect

    event = get_object_or_404(Event, id=event_id, organization=organization)
    title = request.POST.get('note_title', '').strip()
    description = request.POST.get('note_description', '').strip()

    if title and description:
        is_internal = 'is_internal' in request.POST
        EventNote.objects.create(
            title=title,
            description=description,
            is_internal=is_internal,
            created_by=request.user,
            event=event,
        )
        messages.success(request, 'Nota aggiunta')
    else:
        messages.error(request, 'Titolo e descrizione sono obbligatori.')

    return redirect('organization_dashboard', organization_id=organization_id)

@require_POST
@login_required
def delete_note(request, organization_id, note_id):
    organization, membership, permission_redirect = _get_org_and_check_permission(
        request, 
        organization_id, 
        [OrganizationOwnership.RoleChoices.ADMIN.value, OrganizationOwnership.RoleChoices.MANAGER.value], 
        'Non hai i permessi per rimuovere le note'
    )
    if permission_redirect:
        return permission_redirect

    note = get_object_or_404(EventNote, id=note_id, event__organization=organization)
    note.delete()
    messages.success(request, 'Nota eliminata')
    return redirect('organization_dashboard', organization_id=organization_id)


# GESTIONE INVITI 

@require_POST
@login_required
def accept_invitation(request, invitation_id):
    invitation = get_object_or_404(Invitation, id=invitation_id, invited_user=request.user, status=Invitation.InvitationStatusChoices.PENDING.value)
    
    OrganizationOwnership.objects.create(
        role=invitation.role,
        organization=invitation.organization,
        user=request.user
    )
    
    invitation.status = Invitation.InvitationStatusChoices.ACCEPTED.value
    invitation.save()
    
    messages.success(request, f"Hai accettato l'invito! Ora fai parte di {invitation.organization.name}")
    return redirect('user_profile')

@require_POST
@login_required
def reject_invitation(request, invitation_id):
    invitation = get_object_or_404(Invitation, id=invitation_id, invited_user=request.user, status=Invitation.InvitationStatusChoices.PENDING.value)
    
    invitation.status = Invitation.InvitationStatusChoices.REJECTED.value
    invitation.save()
    
    messages.success(request, f"Invito per {invitation.organization.name} rifiutato")
    return redirect('user_profile')

# ello@sgabello.com