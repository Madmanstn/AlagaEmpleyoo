from django.contrib import admin
from .models import AttendanceRecord, LeaveRequest


@admin.register(AttendanceRecord)
class AttendanceRecordAdmin(admin.ModelAdmin):
    list_display = [
        'employee', 'date', 'time_in',
        'time_out', 'status', 'hours_worked'
    ]
    list_filter = ['status', 'date']
    search_fields = ['employee__first_name', 'employee__last_name']
    date_hierarchy = 'date'


@admin.register(LeaveRequest)
class LeaveRequestAdmin(admin.ModelAdmin):
    list_display = [
        'employee', 'leave_type',
        'start_date', 'end_date',
        'total_days', 'status', 'created_at'
    ]
    list_filter = ['status', 'leave_type']
    search_fields = ['employee__first_name', 'employee__last_name']