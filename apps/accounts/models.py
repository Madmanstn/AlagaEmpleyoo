from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = 'admin', 'Admin'
        HR_MANAGER = 'hr_manager', 'HR Manager'
        SUPERVISOR = 'supervisor', 'Supervisor'
        WORKER = 'worker', 'Worker'

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.WORKER
    )
    avatar = models.ImageField(
        upload_to='avatars/',
        blank=True,
        null=True
    )

    def is_hr(self):
        return self.role in ['admin', 'hr_manager']

    def is_supervisor(self):
        return self.role == 'supervisor'

    def is_worker(self):
        return self.role == 'worker'

    def __str__(self):
        return f"{self.get_full_name()} ({self.get_role_display()})"