import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = (
        'Create the admin account from DJANGO_SUPERUSER_USERNAME, '
        'DJANGO_SUPERUSER_PASSWORD and DJANGO_SUPERUSER_EMAIL. '
        'Safe to run on every deploy: the password is only set when the '
        'account is first created, and the admin role is always restored.'
    )

    def handle(self, *args, **options):
        username = os.environ.get('DJANGO_SUPERUSER_USERNAME')
        password = os.environ.get('DJANGO_SUPERUSER_PASSWORD')
        email = os.environ.get('DJANGO_SUPERUSER_EMAIL', '')

        if not username or not password:
            self.stdout.write('Admin credentials not set; skipping admin setup.')
            return

        User = get_user_model()
        user, created = User.objects.get_or_create(
            username=username,
            defaults={'email': email},
        )
        if created:
            user.set_password(password)
        user.is_staff = True
        user.is_superuser = True
        user.is_active = True
        user.role = User.Role.ADMIN
        user.save()

        action = 'Created' if created else 'Updated'
        self.stdout.write(self.style.SUCCESS(f'{action} admin account "{username}".'))
