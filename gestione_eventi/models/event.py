import uuid

from django.db import models


class Event(models.Model):

    class EventTypeChoices(models.TextChoices):
        CULTURAL = "culturale", "Culturale"
        WORKSHOP = "workshop", "Workshop"
        MEETING = "incontri", "Incontro"
        FUNDRAISER = "raccolta fondi", "Raccolta fondi"
        ENTERTAINMENT = "intrattenimento", "Intrattenimento"
        SPORTS = "sport", "Sport"

    class EventStatusChoices(models.TextChoices):
        UPCOMING = "in arrivo", "In arrivo"
        ONGOING = "in corso", "In corso"
        CANCELLED = "cancellato", "Annullato"
        FINISHED = "finito", "Terminato"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=100) 
    description = models.CharField(max_length=1000)
    # POTREBBE ESSERE GESTITA MEGLIO MA BISOGNEREBBE MAPPARE TUTTI I COMUNI, TUTTE LE CITTÀ ETC
    location = models.CharField(max_length=1000)
    # Spostata la logica nella tabella event_note
    # notes = models.CharField(max_length=)
    max_partecipants = models.IntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    # DateField non slava l'orario 
    start_timestamp = models.DateTimeField()
    end_timestamp = models.DateTimeField()
    registration_deadline = models.DateTimeField()
    event_type = models.CharField(max_length=15,choices=EventTypeChoices.choices)
    status = models.CharField(max_length=10, choices=EventStatusChoices.choices, default=EventStatusChoices.UPCOMING)
    # auto_now_add imposta automaticamente la data di creazione
    created_at_timestamp = models.DateTimeField(auto_now_add=True)

    organization = models.ForeignKey("Organization", on_delete=models.CASCADE, related_name="events")


    # clean viene chimata quando ad esempio viene fatto il submit di un ModelForm,
    # non viene chiamata con save()
    def clean(self): 
        from django.core.exceptions import ValidationError

        if self.start_timestamp >= self.end_timestamp: 
            raise ValidationError("La data di fine evento non può essere prima della data di inizio")
        
        if self.registration_deadline > self.start_timestamp:
            raise ValidationError("La data fine iscrizione non può essere dopo l'inizio dell'evento")


    def __str__(self):
        return f"""Event with id : {self.id} for organization : {self.organization}, created at : {self.created_at_timestamp}.\n 
                Title: {self.title} 
                Description: {self.description} 
                Location: {self.location} 
                Max partecipants: {self.max_partecipants} 
                Price: {self.price} 
                Start timestamp: {self.start_timestamp} 
                End timestamp: {self.end_timestamp} 
                Registration deadline: {self.registration_deadline} 
                Event type: {self.event_type} 
                Status: {self.status}
                """


