from django.db import models
from django.contrib.auth.models import AbstractUser

# Create your models here.
class Usuario(AbstractUser):
    matricula = models.CharField(max_length=20, unique=True)
    email = models.EmailField(unique=True)
    REQUIRED_FIELDS = ['email', 'matricula', 'first_name']

    def __str__(self):
        return f"{self.first_name}:{self.matricula}"