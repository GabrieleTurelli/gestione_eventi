import uuid

from django.db import models 
from django.core.exceptions import ValidationError

MAX_PICS = 3

class EventPic(models.Model):

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    image = models.ImageField(upload_to="event_pics/")
    # il related_name serve nei template per l'associazione inversa
    event = models.ForeignKey("Event", on_delete=models.CASCADE, related_name="event_pics")


    """
    Al submit dei form viene chiamato questo metodo e questo override permette di assicurarsi che non vengano inserite più di {MAX_PICS} immagini per evento
    """
    def clean(self):
        super().clean()

        # In modo che se è una validazione su un immagine esistente non viene fatto il check
        is_new = not EventPic.objects.filter(pk=self.pk).exists()
        if not is_new:
            return

        if self.event.event_pics.count() >= MAX_PICS:
            raise ValidationError(f"Impossibile aggiungere un'altra foto, massimo {MAX_PICS} foto possono essere aggiunte")
    
    """
    Con questo override forziamo django ad eseguire la validazione anche quando vengono creati oggetti da codice e 
    non solamente al submit dei form
    """
    def save(self, *args, **kwargs):
        # Stessa logica del metodo clean, il check lo vogliamo fare solamente sulle immagini nuove
        is_new = not EventPic.objects.filter(pk=self.pk).exists()
        if not is_new:
            return
        # Al suo inteno va a chiamare clean() 
        self.full_clean()
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"EventPic with id : {self.id} for event : {self.event}, flyer image path: {self.image.path} "