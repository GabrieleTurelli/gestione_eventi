from django.core.management.base import BaseCommand
from gestione_eventi.models import *

class Command(BaseCommand):
    help = "Svuota tutte le tabelle dell'app gestione_eventi"

    def handle(self, *args, **kwargs):
        self.stdout.write("Pulizia del db")

        EventPic.objects.all().delete()
        OrganizationOwnership.objects.all().delete()
        Event.objects.all().delete()
        Organization.objects.all().delete()
        User.objects.all().delete()
        Registration.objects.all().delete()
        EventPic.objects.all().delete()
        EventNote.objects.all().delete()

        self.stdout.write("Pulizia eseguita ")