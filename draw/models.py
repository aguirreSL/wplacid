from django.contrib.auth.models import AbstractUser
from django.db import models

class CustomUser(AbstractUser):
	pixels = models.IntegerField(default=1000)
	max_pixels = models.IntegerField(default=1000)
from django.db import models

# Create your models here.
