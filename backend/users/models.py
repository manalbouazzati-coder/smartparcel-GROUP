from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = 'admin', 'Administrateur'
        COMMERCANT = 'commercant', 'Commerçant'
        EXPLOITANT = 'exploitant', 'Exploitant transport'
        AGENT_HUB = 'agent_hub', 'Agent de hub'
        LIVREUR = 'livreur', 'Livreur'
        FINANCE = 'finance', 'Responsable finance'

    role = models.CharField(max_length=20, choices=Role.choices, default=Role.COMMERCANT)
    telephone = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"