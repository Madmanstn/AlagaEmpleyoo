from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from datetime import date


@login_required
def dashboard_view(request):
    today = date.today()
    user = request.user

    # ── WORKER VIEW ──────────────────────────────
    if user.role == 'worker':
        try:
            from apps.attendance.models import AttendanceRecord
            my_recent_attendance = AttendanceRecord.objects.filter(
                employee=user
            ).order_by('-date')[:7]
        except Exception:
            my_recent_attendance = []

        try:
            from apps.projects.models import Task
            my_tasks = Task.objects.filter(
                assigned_to=user,
                is_completed=False
            ).order_by('due_date')[:5]
        except Exception:
            my_tasks = []

        return render(request, 'analytics/dashboard.html', {
            'my_recent_attendance': my_recent_attendance,
            'my_tasks': my_tasks,
        })

    # ── HR MANAGER / SUPERVISOR VIEW ─────────────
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
        ).select_related('employee').order_by('-time_in')[:10]
    except Exception:
        present_today = absent_today = late_today = 0
        recent_attendance = []

    try:
        from apps.employees.models import EmployeeProfile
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
        top_performers = EmployeeProfile.objects.filter(
            employment_status='active'
        ).select_related('user')[:5]
    except Exception:
        total_workers = available_workers = overloaded_workers = 0
        available_workers_list = []
        top_performers = []

    try:
        from apps.projects.models import Project
        active_projects = Project.objects.filter(
            status='active'
        ).count()
        # ✅ Fixed — use 'assignments' not 'projectassignment_set'
        active_projects_list = Project.objects.filter(
            status='active'
        ).prefetch_related('assignments')[:5]
    except Exception:
        active_projects = 0
        active_projects_list = []

    return render(request, 'analytics/dashboard.html', {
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
        'top_performers': top_performers,
        'avg_performance': 0,
    })