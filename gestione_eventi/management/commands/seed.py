import requests
import os
from dateutil import tz

from faker import Faker
from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile
from dotenv import load_dotenv

from gestione_eventi.models import (
    Organization,
    OrganizationOwnership,
    Registration,
    Event,
    User,
    EventPic,
    Invitation
)

load_dotenv()
UNSPLASH_ACCESS_KEY = os.getenv("UNSPLASH_ACCESS_KEY")
if not UNSPLASH_ACCESS_KEY:
    raise EnvironmentError("Manca la key di unsplash, va creata su https://unsplash.com/oauth/applications")

class Command(BaseCommand):
    help = "Popola il database con dati finti di test"

    def get_unsplash_pic(self, fake: Faker, event: Event, index: int):
        url = "https://api.unsplash.com/photos/random"
        params = {
            "query": "event",
        }
        headers = {
            "Authorization": f"Client-ID {UNSPLASH_ACCESS_KEY}"
        }

        try:
            risposta = requests.get(url, params=params, headers=headers, timeout=10)

            if risposta.status_code != 200:
                self.stdout.write(f"Errore da unsplash {risposta.text}")

            data = risposta.json()
            image_url = data["urls"]["regular"] 

            image_response = requests.get(image_url, timeout=10)
            if image_response.status_code != 200:
                self.stdout.write("")
            image = ContentFile(
                image_response.content,
                name=f"evento_{event.id}_{index}.jpg"
            )
            return image

        except requests.RequestException as e:
            self.stdout.write(f"Errore download immagine: {e}") 

    def handle(self, *args, **kwargs):
        fake = Faker(["it_IT"])
        
        self.stdout.write("Inizio seed")

        User.objects.filter(email="demo@example.com").delete()
        demo_user = User.objects.create_user(
            username="demo_user",
            email="demo@example.com",
            password="password123",
            first_name="Demo",
            last_name="User",
            age=30,
            sex=User.SexChoices.MALE
        )

        org_admin = Organization.objects.create(
            name="Ingegneri UNIBS",
            description="Software House casareccia di studenti di ingegneria informatica ",
            email="tech@studenti.unibs.it",
            phone="3331234567",
            address="Via Branze 18, Brescia"
        )
        OrganizationOwnership.objects.create(
            user=demo_user,
            organization=org_admin,
            role=OrganizationOwnership.RoleChoices.ADMIN.value
        )

        org_manager = Organization.objects.create(
            name="Club Lettura",
            description="Gruppo di lettura",
            email="info@clublettura.it",
            phone="3337654321",
            address="Piazza delle Lettere 12, Firenze"
        )
        OrganizationOwnership.objects.create(
            user=demo_user,
            organization=org_manager,
            role=OrganizationOwnership.RoleChoices.MANAGER.value
        )

        org_member = Organization.objects.create(
            name="Società Sportiva",
            description="Club di atletica e sport all'aria aperta.",
            email="sport@societasportiva.it",
            phone="3339876543",
            address="Viale dello Sport 7, Roma"
        )
        OrganizationOwnership.objects.create(
            user=demo_user,
            organization=org_member,
            role=OrganizationOwnership.RoleChoices.MEMBER.value
        )

        org_invited = Organization.objects.create(
            name="Comitato Quartiere",
            description="Associazione dei cittadini per il miglioramento del quartiere.",
            email="comitato@quartiere.it",
            phone="3335556667",
            address="Via Roma 1, Torino"
        )

        for org in [org_manager, org_member, org_invited]:
            admin_user = User.objects.create_user(
                username=f"admin_{org.name.split()[0].lower()}",
                email=f"admin@{org.name.split()[0].lower()}.it",
                password="password123",
                first_name="Admin",
                last_name=org.name.split()[0],
                age=35,
                sex=User.SexChoices.FEMALE
            )
            OrganizationOwnership.objects.create(
                user=admin_user,
                organization=org,
                role=OrganizationOwnership.RoleChoices.ADMIN.value
            )

        Invitation.objects.create(
            organization=org_invited,
            invited_user=demo_user,
            role=OrganizationOwnership.RoleChoices.MEMBER.value,
            status=Invitation.InvitationStatusChoices.PENDING.value
        )

        self.stdout.write("Seed altre organizzazioni generiche")
        for _ in range(5): 
            Organization.objects.create(
                name=fake.company(),
                description=fake.text(max_nb_chars=200),
                email=fake.email(),
                phone=fake.phone_number(),
                address=fake.address()
            )

        self.stdout.write("Seed eventi per organizzazioni demo")
        all_orgs = list(Organization.objects.all())
        for org in all_orgs:
            for i in range(2):
                start_timestamp = fake.date_time_between(start_date="-1M", end_date="+1y", tzinfo=tz.gettz("Europe/Rome"))
                Event.objects.create(
                    title=f"Evento {i+1} - {org.name}",
                    description=fake.text(max_nb_chars=200),
                    location=fake.address(),
                    max_partecipants=fake.random_int(min=10, max=100),
                    price=fake.random_number(digits=2),
                    start_timestamp=start_timestamp,
                    end_timestamp=fake.date_time_between(start_date=start_timestamp, end_date="+1w", tzinfo=tz.gettz("Europe/Rome")),
                    registration_deadline=fake.date_time_between(start_date="-1w", end_date=start_timestamp, tzinfo=tz.gettz("Europe/Rome")),
                    event_type=fake.random_element(elements=Event.EventTypeChoices.values),   
                    status=Event.EventStatusChoices.UPCOMING,
                    organization=org
                )

        self.stdout.write("Seed immagini per gli eventi")
        for event in Event.objects.all():
            num_immagini = fake.random_int(min=1, max=3)
            for i in range(num_immagini):
                image = self.get_unsplash_pic(fake, event, i)
                if image:  
                    EventPic.objects.create(event=event, image=image)

        self.stdout.write("Seed di altri utenti generici e rispetti associazioni")
        generics = []
        for _ in range(15):
            sex = fake.random_element(elements=User.SexChoices.values)
            first_name = fake.first_name_male() if sex == User.SexChoices.MALE else fake.first_name_female()
            last_name = fake.last_name()
            u = User.objects.create_user(
                username=f"{first_name}_{last_name}".lower(),
                email=fake.email(),
                password="password123",
                first_name=first_name,
                last_name=last_name,
                age=fake.random_int(min=14, max=80),
                sex=sex
            )
            generics.append(u)

        for u in generics:
            org = fake.random_element(elements=all_orgs)
            role = fake.random_element(elements=OrganizationOwnership.RoleChoices.values)
            if not OrganizationOwnership.objects.filter(organization=org, user=u).exists():
                OrganizationOwnership.objects.create(
                    role=role,
                    organization=org,
                    user=u
                )

        self.stdout.write("Seed iscrizioni (registrations) agli eventi")
        all_users = [demo_user] + generics
        all_events = list(Event.objects.all())

        for event in all_events:
            num_participants = fake.random_int(min=2, max=min(event.max_partecipants, len(all_users) - 1))
            participants = fake.random_elements(elements=all_users, length=num_participants, unique=True)
            for user in participants:
                Registration.objects.get_or_create(
                    user=user,
                    event=event
                )

        self.stdout.write(self.style.SUCCESS("Seeding completato!"))

# le credenziali da usare
# Email (Login):  demo@example.com
# Password:  password123
# Nome completo: Demo User