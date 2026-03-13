from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.utils import timezone


@login_required
def dashboard_view(request):
    from apps.employees.models import EmployeeProfile
    from datetime import date

    today = date.today()

    # Try to get data safely
    # (will return 0 if apps not migrated yet)
    try:
        from apps.attendance.models import AttendanceRecord
        present_today = AttendanceRecord.objects.filter(
            date=today, status='present'
        ).count()
        absent_today = AttendanceRecord.objects.filter(
            date=today, status='absent'
        ).count()
        late_today = AttendanceRecord.objects.filter(
            date=today, status='late'
        ).count()
        recent_attendance = AttendanceRecord.objects.filter(
            date=today
        ).select_related('employee')[:10]
    except Exception:
        present_today = absent_today = late_today = 0
        recent_attendance = []

    try:
        total_workers = EmployeeProfile.objects.filter(
            employment_status='active'
        ).count()
        available_workers = EmployeeProfile.objects.filter(
            is_available=True,
            employment_status='active'
        ).count()
        overloaded_workers = EmployeeProfile.objects.filter(
            current_workload_hours__gte=40,
            employment_status='active'
        ).count()
        available_workers_list = EmployeeProfile.objects.filter(
            is_available=True,
            employment_status='active'
        ).select_related('user')[:5]
    except Exception:
        total_workers = available_workers = overloaded_workers = 0
        available_workers_list = []

    try:
        from apps.projects.models import Project
        active_projects = Project.objects.filter(status='active').count()
        active_projects_list = Project.objects.filter(
            status='active'
        ).prefetch_related('projectassignment_set')[:5]
    except Exception:
        active_projects = 0
        active_projects_list = []

    context = {
        'total_workers': total_workers,
        'present_today': present_today,
        'absent_today': absent_today,
        'late_today': late_today,
        'active_projects': active_projects,
        'active_projects_list': active_projects_list,
        'available_workers': available_workers,
        'available_workers_list': available_workers_list,
        'overloaded_workers': overloaded_workers,
        'recent_attendance': recent_attendance,
        'avg_performance': 0,
    }
    return render(request, 'analytics/dashboard.html', context)