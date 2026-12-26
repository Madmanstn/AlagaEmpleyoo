import io
import os
from unittest import mock

from django.core.management import call_command
from django.test import TestCase

from .models import User

ADMIN_ENV = {
    'DJANGO_SUPERUSER_USERNAME': 'demoadmin',
    'DJANGO_SUPERUSER_EMAIL': 'admin@example.com',
    'DJANGO_SUPERUSER_PASSWORD': 'S3cure-pass-123',
}


def run_ensure_admin(env):
    with mock.patch.dict(os.environ, env):
        for key in ADMIN_ENV:
            if key not in env:
                os.environ.pop(key, None)
        call_command('ensure_admin', stdout=io.StringIO())


class EnsureAdminCommandTests(TestCase):
    def test_creates_superuser_with_admin_role(self):
        run_ensure_admin(ADMIN_ENV)

        user = User.objects.get(username='demoadmin')
        self.assertTrue(user.is_superuser)
        self.assertTrue(user.is_staff)
        self.assertEqual(user.role, User.Role.ADMIN)
        self.assertEqual(user.email, 'admin@example.com')
        self.assertTrue(user.check_password('S3cure-pass-123'))

    def test_rerun_keeps_password_changed_in_app_and_restores_role(self):
        run_ensure_admin(ADMIN_ENV)
        user = User.objects.get(username='demoadmin')
        user.set_password('changed-in-app')
        user.role = User.Role.WORKER
        user.save()

        run_ensure_admin(ADMIN_ENV)

        user.refresh_from_db()
        self.assertTrue(user.check_password('changed-in-app'))
        self.assertEqual(user.role, User.Role.ADMIN)
        self.assertEqual(User.objects.filter(username='demoadmin').count(), 1)

    def test_does_nothing_without_credentials(self):
        run_ensure_admin({})

        self.assertFalse(User.objects.exists())
