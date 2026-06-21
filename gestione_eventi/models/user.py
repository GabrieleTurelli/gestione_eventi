import uuid

from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):

    class SexChoices(models.TextChoices):
        MALE = "Male"
        FEMALE = "Female"

    id = models.UUIDField(primary_key=True,default=uuid.uuid4, editable=False)

    # SONO GESTITI DIRETTAMENTE DA DJANGO
    # first_name = models.CharField(max_length=50)
    # last_name = models.CharField(max_length=50)
    # email = models.EmailField()
    # password_hash = models.CharField(max_length=255)

    # IN QUESTO MODO LA MAIL VIENE USATO COME METODO DI LOGIN PRIMARIO A
    # AL POSTO DELLO USERNAME
    email = models.EmailField(unique=True)
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    age = models.IntegerField()
    sex = models.CharField(max_length=6,choices=SexChoices.choices)

    def __str__(self):
        return f"User with id : {self.id}, username : {self.username}, email : {self.email}, first name : {self.first_name}, last name : {self.last_name}, age : {self.age}, sex : {self.sex}"
