import uuid
from django.db import models

from gestione_eventi.models.organization_ownership import OrganizationOwnership

class Invitation(models.Model):
    class InvitationStatusChoices(models.TextChoices):
        PENDING = "in attesa", "In attesa"
        ACCEPTED = "accettato", "Accettato"
        REJECTED = "rifiutato", "Rifiutato"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey("Organization", on_delete=models.CASCADE, related_name="invitations")
    invited_user = models.ForeignKey("User", on_delete=models.CASCADE, related_name="invitations")
    role = models.CharField(
        max_length=15, 
        choices=OrganizationOwnership.RoleChoices.choices,
        default='member'
    )
    status = models.CharField(
        max_length=10, 
        choices=InvitationStatusChoices.choices, 
        default=InvitationStatusChoices.PENDING
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Invito per {self.invited_user.email} in {self.organization.name} ({self.status})"
