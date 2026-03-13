from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = [
        'username', 'first_name', 'last_name',
        'email', 'role', 'is_active'
    ]
    list_filter = ['role', 'is_active', 'is_staff']
    search_fields = ['username', 'first_name', 'last_name', 'email']

    # Add role field to the user edit form
    fieldsets = UserAdmin.fieldsets + (
        ('AlagaEmpleyo', {
            'fields': ('role', 'avatar')
        }),
    )

    # Add role field to the add user form
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('AlagaEmpleyo', {
            'fields': ('role',)
        }),
    )