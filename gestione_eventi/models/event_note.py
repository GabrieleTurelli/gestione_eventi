import uuid

from django.db import models


class EventNote(models.Model):

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=100)
    description = models.CharField(max_length=1000)

    # related name definisce il nome relazione inversa  
    created_at_timestamp = models.DateTimeField(auto_now_add=True)
    is_internal = models.BooleanField(default=True)
    created_by = models.ForeignKey("User", on_delete=models.CASCADE, related_name="notes")
    event = models.ForeignKey("Event", on_delete=models.CASCADE, related_name="notes")


    def __str__(self):
        return f"""EventNote with id : {self.id} for event : {self.event}, created by : {self.created_by}, at : {self.created_at_timestamp}.\n 
                Title: {self.title} 
                Description: {self.description} 
                """
