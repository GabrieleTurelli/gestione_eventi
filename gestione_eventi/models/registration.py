
import uuid

from django.db import models


class Registration(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at_timestamp = models.DateTimeField(auto_now_add=True)

    user = models.ForeignKey("User", on_delete=models.CASCADE, related_name="user_registrations")
    event = models.ForeignKey("Event", on_delete=models.CASCADE, related_name="event_registrations")

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user_id", "event_id"],
                name="unique_user_event_registration"
            )
        ]

    def __str__(self):
        return f"Registration with id : {self.id} for event : {self.event}, user : {self.user}, created at : {self.created_at_timestamp}"