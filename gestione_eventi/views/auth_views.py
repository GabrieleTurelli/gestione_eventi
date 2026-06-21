from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_GET, require_http_methods
from django.shortcuts import redirect, render 
from django.contrib import auth, messages
from django.core.exceptions import ValidationError

from gestione_eventi.models.user import User
from gestione_eventi.models.invitation import Invitation

@require_GET
@login_required
def me(request):
    if not request.user.is_authenticated:
        return redirect('login')

    registrations = request.user.user_registrations.select_related('event').order_by('-event__start_timestamp')
    organizations = request.user.memberships.select_related('organization').order_by('-organization__name')
    pending_invitations = request.user.invitations.filter(status=Invitation.InvitationStatusChoices.PENDING.value).select_related('organization')

    return render(request, 'auth/me.html', {
        "registrations": registrations,
        "organizations": organizations,
        "pending_invitations": pending_invitations,
    })

@require_http_methods(["GET", "POST"])
def login(request):
    if request.user.is_authenticated:
        return redirect('event_list')
    
    if request.method == "POST":
        email = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        user = auth.authenticate(request, username=email, password=password)

        if user is not None:
            auth.login(request, user)
            next_url = request.GET.get("next", "/")
            return redirect(next_url)
        else:
            messages.error(request, "Credenziali non valide")
    return render(request, 'auth/login.html')

@require_http_methods(["GET", "POST"])
def signin(request):
    if request.user.is_authenticated:
        return redirect('event_list')

    if request.method == "POST":
        form = request.POST
        username = form.get('username', '').strip()
        email = form.get('email', '').strip()
        password = form.get('password', '')
        password_confirm = form.get('password_confirm', '')
        first_name = form.get('first_name', '').strip()
        last_name = form.get('last_name', '').strip()
        age = form.get('age', '')
        sex = form.get('sex', '')

        if password != password_confirm:
            messages.error(request, 'Le password non coincidono')
            return render(request, 'auth/signin.html')

        if User.objects.filter(email=email).exists():
            messages.error(request, 'Esiste gia un account con questa email')
            return render(request, 'auth/signin.html')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Questo nome utente è gia utilizzato')
            return render(request, 'auth/signin.html')

        if not age:
            messages.error(request, 'Il campo età è obbligatorio.')
            return render(request, 'auth/signin.html')

        try:
            age_val = int(age)
        except ValueError:
            messages.error(request, 'L\'età inserita deve essere un numero valido.')
            return render(request, 'auth/signin.html')

        if sex not in User.SexChoices.values:
            messages.error(request, 'La scelta del sesso selezionato non è valida.')
            return render(request, 'auth/signin.html')

        try:
            user = User(
                username=username,
                email=email,
                first_name=first_name,
                last_name=last_name,
                age=age_val,
                sex=sex,
            )
            user.set_password(password)
            user.full_clean()
            user.save()
            auth.login(request, user)
            messages.success(request, 'Account creato')
            return redirect("event_list") 
        except ValidationError as e:
            if hasattr(e, 'message_dict'):
                for field, errors in e.message_dict.items():
                    for error in errors:
                        messages.error(request, f"{field.capitalize()}: {error}")
            else:
                for error in e.messages:
                    messages.error(request, error)
            return render(request, 'auth/signin.html')
        except Exception:
            messages.error(request, 'Errore durante il signin')

    return render(request, 'auth/signin.html') 


@login_required
@require_http_methods(["GET", "POST"])
def edit_profile(request):
    user = request.user
    if request.method == "POST":
        form = request.POST
        username = form.get("username", "").strip()
        first_name = form.get("first_name", "").strip()
        last_name = form.get("last_name", "").strip()
        age = form.get("age", "")
        sex = form.get("sex", "")
        password = form.get("password", "")

        if not user.check_password(password):
            messages.error(request, "Password attuale non corretta.")
            return render(request, "auth/edit_profile.html", {"user": user})

        if User.objects.filter(username=username).exclude(id=user.id).exists():
            messages.error(request, "Questo nome utente è già utilizzato.")
            return render(request, "auth/edit_profile.html", {"user": user})

        if age:
            try:
                age_val = int(age)
            except ValueError:
                messages.error(request, "L'età deve essere un numero valido.")
                return render(request, "auth/edit_profile.html", {"user": user})
        else:
            messages.error(request, "L'età è un campo obbligatorio.")
            return render(request, "auth/edit_profile.html", {"user": user})

        try:
            user.username = username
            user.first_name = first_name
            user.last_name = last_name
            user.age = age_val
            user.sex = sex
            user.full_clean()
            user.save()
            messages.success(request, "Profilo aggiornato con successo.")
            return redirect("user_profile")
        except ValidationError as e:
            if hasattr(e, 'message_dict'):
                for field, errors in e.message_dict.items():
                    for error in errors:
                        messages.error(request, f"{field.capitalize()}: {error}")
            else:
                for error in e.messages:
                    messages.error(request, error)
        except Exception:
            messages.error(request, "Errore durante l'aggiornamento del profilo.")

    return render(request, "auth/edit_profile.html", {"user": user})