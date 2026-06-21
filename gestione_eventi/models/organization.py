import uuid

from django.db import models


class Organization(models.Model): 

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, unique=True)
    description = models.CharField(max_length=1000)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    address = models.CharField(max_length=200)

    created_at_timestamp = models.DateTimeField(auto_now_add=True)
    

    def __str__(self):
        return f"Organization with id : {self.id}, name : {self.name}, description : {self.description}, email : {self.email}, phone : {self.phone}, address : {self.address}, created at : {self.created_at_timestamp}"