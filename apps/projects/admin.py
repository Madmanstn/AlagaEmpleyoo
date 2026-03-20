from django.contrib import admin
from .models import Project, ProjectAssignment, Task, WorkloadSnapshot


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'status', 'phase',
        'priority', 'location',
        'get_worker_count', 'deadline'
    ]
    list_filter = ['status', 'phase', 'priority']
    search_fields = ['name', 'location']


@admin.register(ProjectAssignment)
class ProjectAssignmentAdmin(admin.ModelAdmin):
    list_display = [
        'employee', 'project', 'role',
        'assigned_date', 'is_active', 'is_ai_assigned'
    ]
    list_filter = ['is_active', 'is_ai_assigned']
    search_fields = ['employee__first_name', 'project__name']


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = [
        'title', 'project', 'assigned_to',
        'status', 'due_date', 'is_completed'
    ]
    list_filter = ['status', 'is_completed']
    search_fields = ['title', 'project__name']


@admin.register(WorkloadSnapshot)
class WorkloadSnapshotAdmin(admin.ModelAdmin):
    list_display = [
        'employee', 'date', 'active_tasks',
        'active_projects', 'total_hours_assigned', 'is_overloaded'
    ]
    list_filter = ['is_overloaded', 'date']