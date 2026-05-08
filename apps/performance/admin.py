from django.contrib import admin
from .models import KPI, SupervisorRating, PerformanceGoal


@admin.register(KPI)
class KPIAdmin(admin.ModelAdmin):
    list_display = (
        'employee', 'period',
        'productivity', 'efficiency', 'attendance_rate',
        'quality_of_work', 'team_collaboration', 'safety_compliance',
        'kpi_score',
    )
    list_filter = ('period',)
    search_fields = ['employee__first_name', 'employee__last_name']
    readonly_fields = ('kpi_score',)


@admin.register(SupervisorRating)
class SupervisorRatingAdmin(admin.ModelAdmin):
    list_display = ('employee', 'supervisor', 'period', 'overall_score', 'created_at')
    list_filter = ['period']
    search_fields = ['employee__first_name', 'employee__last_name']


@admin.register(PerformanceGoal)
class PerformanceGoalAdmin(admin.ModelAdmin):
    list_display = ['employee', 'title', 'target_date', 'status', 'is_ai_suggested']
    list_filter = ['status', 'is_ai_suggested']