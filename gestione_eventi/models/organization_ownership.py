import uuid

from django.db import models 


class OrganizationOwnership(models.Model): 
    # RBAC
    class RoleChoices(models.TextChoices):
        # Admin fa tutto
        ADMIN = "admin"

        # Manager può modificare tutti gli attributi degli eventi della sua organizzazione
        # ma non può nè creare nè eliminare.
        MANAGER = "manager"
        # Member visualizza e basta, come un semplice utente loggato, ma avrà un badge che dice che fa
        # parte di quell'organizzazione
        MEMBER = "member"

    # inserito perchè django non supprta le chiavi primare composte 
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False) 
    role = models.CharField(max_length=10, choices=RoleChoices.choices)

    organization = models.ForeignKey("Organization", on_delete=models.CASCADE, related_name="memberships")
    user = models.ForeignKey("User", on_delete=models.CASCADE, related_name="memberships") 

    class Meta: 
        constraints = [
            models.UniqueConstraint(
                fields = ["organization_id", "user_id"],
                name="unique_org_user_membership"
            )
        ]

    def __str__(self):
        return f"OrganizationOwnership with id : {self.id} for organization : {self.organization}, user : {self.user}, role : {self.role}"