from datetime import timezone

from django.shortcuts import render, get_object_or_404, redirect
from ..models import Event, Registration
from django.views.decorators.http import require_GET, require_POST 
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.contrib import messages
from django.db import transaction

@require_GET
def event_list(request):
    # L'ORDER BY "-" ordina in modo decrescente in base al inizio dell'evento, dal più vicino al più lontano
    # select_related fa un join sulla foreign key di events, ovvero su organization
    events = Event.objects.select_related('organization').order_by('-start_timestamp')
    print(events)

    # Search params "type" che permette di scegliere da un select quale tipo di eventi visualizzare
    event_type = request.GET.get('type')
    if event_type:
        events = events.filter(event_type=event_type)

    # Search params "status" che permette di scegliere da un select quale stato di eventi visualizzare
    status = request.GET.get('status')
    if status:
        events = events.filter(status=status)

    # rtiorna la view con il context formato da eventi, selected_types e status se specificati 
    return render(request, 'events/list.html', {
        'events': events,
        'event_types': Event.EventTypeChoices.choices,
        'selected_type': event_type or '',
        'event_status': Event.EventStatusChoices.choices,
        'selected_status': status or '',
    })

@require_GET
def event_detail(request, event_id):
    event = get_object_or_404(Event.objects.select_related("organization"), id=event_id)
    is_registered = request.user.is_authenticated and Registration.objects.filter(user=request.user, event=event).exists()
    is_authenticated = request.user.is_authenticated
    is_full = event.event_registrations.count() >= event.max_partecipants
    is_deadline_passed = event.registration_deadline < timezone.now()
    can_register = event.status == Event.EventStatusChoices.UPCOMING.value and not is_deadline_passed and not is_full and not is_registered
    print("can_register:", can_register)
    print("is_registered:", is_registered)
    print("is_full:", is_full)
    print("is_deadline_passed:", is_deadline_passed)
    print("event.status:", event.status)
    print("event.registration_deadline:", event.registration_deadline)
    print("timezone.now():", timezone.now())

    public_notes = event.notes.filter(is_internal=False).order_by('-created_at_timestamp')

    return render(request, 'events/detail.html', {
        'event': event,
        'is_authenticated': is_authenticated,
        'is_registered': is_registered,
        'is_full': is_full, 
        'is_deadline_passed':is_deadline_passed, 
        'can_register':can_register, 
        'public_notes': public_notes,
        })


@require_POST
@login_required
def book_event(request, event_id): 
    with transaction.atomic():
        event = get_object_or_404(Event.objects.select_for_update(), id=event_id)

        if event.status != Event.EventStatusChoices.UPCOMING.value:
            messages.error(request, "Non puoi iscriverti ad un evento che non è in programma" ) 
            return redirect("event_detail", event_id=event_id)

        if event.registration_deadline < timezone.now():
            messages.error(request, "Iscrizioni chiuse") 
            return redirect("event_detail", event_id=event_id)

        if event.event_registrations.filter(user=request.user).exists():
            messages.error(request, "Sei già iscritto") 
            return redirect("event_detail", event_id=event_id)

        if event.event_registrations.count() >= event.max_partecipants:
            messages.error(request, "Non ci sono più posti disponibili") 
            return redirect("event_detail", event_id=event_id)

        Registration.objects.create(user=request.user, event=event)
        messages.success(request, "Iscrizione effettuata con successo")
        return redirect('event_detail', event_id=event_id)

@require_POST
@login_required
def unbook_event(request, event_id): 
    event = get_object_or_404(Event, id=event_id)

    Registration.objects.filter(user=request.user, event=event).delete()
    messages.success(request, "Iscrizione annullata con successo")
    return redirect('event_detail', event_id=event_id)

