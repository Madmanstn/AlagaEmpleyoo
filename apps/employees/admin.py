from django.contrib import admin
from .models import Department, Skill, EmployeeProfile


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ['name', 'head', 'created_at']
    search_fields = ['name']


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ['name', 'category']
    search_fields = ['name']


@admin.register(EmployeeProfile)
class EmployeeProfileAdmin(admin.ModelAdmin):
    list_display = [
        'user', 'employee_id', 'trade',
        'department', 'employment_status', 'is_available'
    ]
    list_filter = [
        'trade', 'employment_status',
        'is_available', 'department'
    ]
    search_fields = [
        'user__first_name',
        'user__last_name',
        'employee_id'
    ]