from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from datetime import date
import json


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
        from apps.projects.models import ProjectAssignment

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

        # ✅ Performance chart data
        performance_labels = json.dumps([
            p.user.first_name or p.user.username
            for p in top_performers
        ])
        performance_scores = json.dumps([
            p.get_performance_score()
            for p in top_performers
        ])

        
        # ✅ Workload — count active project assignments
        all_profiles = EmployeeProfile.objects.filter(
            employment_status='active'
        ).select_related('user')

        workload_labels = []
        workload_data = []

        for p in all_profiles:
            count = ProjectAssignment.objects.filter(
                employee=p.user,
                is_active=True
            ).count()
            # ✅ Include ALL workers even with 0 assignments
            name = p.user.first_name or p.user.username
            workload_labels.append(name)
            workload_data.append(count)

        print(f"DEBUG workload_labels: {workload_labels}")
        print(f"DEBUG workload_data: {workload_data}")

        workload_labels = json.dumps(workload_labels)
        workload_hours = json.dumps(workload_data)

    except Exception as e:
        print(f"Error: {e}")
        total_workers = available_workers = overloaded_workers = 0
        available_workers_list = []
        top_performers = []
        performance_labels = json.dumps([])
        performance_scores = json.dumps([])
        workload_labels = json.dumps([])
        workload_hours = json.dumps([])

    try:
        from apps.projects.models import Project
        from apps.ai_assistant.models import AIAssignmentLog
        active_projects = Project.objects.filter(
            status='active'
        ).count()
        active_projects_list = Project.objects.filter(
            status='active'
        ).prefetch_related('assignments')[:5]
        ai_recommendations = AIAssignmentLog.objects.filter(
            status='pending'
        ).count()
    except Exception:
        active_projects = 0
        active_projects_list = []
        ai_recommendations = 0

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
        'ai_recommendations': ai_recommendations,
        'performance_labels': performance_labels,
        'performance_scores': performance_scores,
        'workload_labels': workload_labels,
        'workload_hours': workload_hours,
    })