from django.contrib import admin
from .models import AIAssignmentLog, AIInsight


@admin.register(AIAssignmentLog)
class AIAssignmentLogAdmin(admin.ModelAdmin):
    list_display = [
        'recommended_employee', 'project',
        'match_score', 'status', 'created_at'
    ]
    list_filter = ['status']
    search_fields = [
        'recommended_employee__first_name',
        'project__name'
    ]


@admin.register(AIInsight)
class AIInsightAdmin(admin.ModelAdmin):
    list_display = [
        'employee', 'insight_type',
        'analysis_period', 'created_at'
    ]
    list_filter = ['insight_type']
    search_fields = ['employee__first_name']