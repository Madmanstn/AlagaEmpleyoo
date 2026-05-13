from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Avg, Q
from datetime import date, timedelta
from apps.accounts.decorators import not_worker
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
        on_leave_today = AttendanceRecord.objects.filter(
            date=today, status='on_leave'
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
            employment_status='active',
            user__role='worker'
        ).count()
        available_workers = EmployeeProfile.objects.filter(
            is_available=True,
            employment_status='active',
            user__role='worker'
        ).count()
        overloaded_workers = EmployeeProfile.objects.filter(
            current_workload_hours__gte=40,
            employment_status='active',
            user__role='worker'
        ).count()
        available_workers_list = EmployeeProfile.objects.filter(
            is_available=True,
            employment_status='active',
            user__role='worker'
        ).select_related('user')[:5]
        top_performers = EmployeeProfile.objects.filter(
            employment_status='active',
            user__role='worker'
        ).select_related('user')[:5]

        performance_labels = json.dumps([
            p.user.first_name or p.user.username
            for p in top_performers
        ])
        performance_scores = json.dumps([
            p.get_performance_score()
            for p in top_performers
        ])

        all_profiles = EmployeeProfile.objects.filter(
            employment_status='active',
            user__role='worker'
        ).select_related('user')

        workload_labels = []
        workload_data = []

        for p in all_profiles:
            count = ProjectAssignment.objects.filter(
                employee=p.user,
                is_active=True
            ).count()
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
        'on_leave_today': on_leave_today,
    })


@login_required
@not_worker
def system_analytics_view(request):
    today = date.today()

    # ── DATE RANGES ──────────────────────────────────────
    last_6_months = [today.replace(day=1) - timedelta(days=30 * i) for i in range(5, -1, -1)]
    month_labels = json.dumps([d.strftime('%b %Y') for d in last_6_months])

    # ── ATTENDANCE ANALYTICS ─────────────────────────────
    from apps.attendance.models import AttendanceRecord, LeaveRequest
    from apps.accounts.models import User
    from apps.employees.models import EmployeeProfile

    total_workers = User.objects.filter(role='worker').count()

    monthly_present, monthly_late, monthly_absent, monthly_on_leave = [], [], [], []
    for d in last_6_months:
        month_end = (d.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)
        qs = AttendanceRecord.objects.filter(date__range=[d, month_end])
        monthly_present.append(qs.filter(status='present').count())
        monthly_late.append(qs.filter(status='late').count())
        monthly_absent.append(qs.filter(status='absent').count())
        monthly_on_leave.append(qs.filter(status='on_leave').count())

    total_records = AttendanceRecord.objects.count()
    total_present_late = AttendanceRecord.objects.filter(status__in=['present', 'late']).count()
    overall_attendance_rate = round((total_present_late / total_records * 100), 1) if total_records else 0

    present_today = AttendanceRecord.objects.filter(date=today, status='present').count()
    late_today = AttendanceRecord.objects.filter(date=today, status='late').count()
    absent_today = AttendanceRecord.objects.filter(date=today, status='absent').count()
    on_leave_today = AttendanceRecord.objects.filter(date=today, status='on_leave').count()

    late_workers = (
        AttendanceRecord.objects.filter(status='late')
        .values('employee__first_name', 'employee__last_name')
        .annotate(late_count=Count('id'))
        .order_by('-late_count')[:5]
    )
    late_worker_labels = json.dumps([f"{w['employee__first_name']} {w['employee__last_name']}" for w in late_workers])
    late_worker_counts = json.dumps([w['late_count'] for w in late_workers])

    leave_pending = LeaveRequest.objects.filter(status='pending').count()
    leave_approved = LeaveRequest.objects.filter(status='approved').count()
    leave_denied = LeaveRequest.objects.filter(status='denied').count()

    leave_by_type = (
        LeaveRequest.objects.values('leave_type')
        .annotate(count=Count('id'))
        .order_by('-count')
    )
    leave_type_labels = json.dumps([l['leave_type'].replace('_', ' ').title() for l in leave_by_type])
    leave_type_counts = json.dumps([l['count'] for l in leave_by_type])

    # ── WORKFORCE ANALYTICS ──────────────────────────────
    available_workers = EmployeeProfile.objects.filter(is_available=True, employment_status='active').count()
    overloaded_workers = EmployeeProfile.objects.filter(current_workload_hours__gte=40, employment_status='active').count()
    on_leave_workers = EmployeeProfile.objects.filter(employment_status='on_leave').count()
    inactive_workers = EmployeeProfile.objects.filter(employment_status='inactive').count()

    trade_dist = (
        EmployeeProfile.objects.filter(employment_status='active')
        .values('trade')
        .annotate(count=Count('id'))
        .order_by('-count')
    )
    trade_labels = json.dumps([t['trade'].replace('_', ' ').title() for t in trade_dist])
    trade_counts = json.dumps([t['count'] for t in trade_dist])

    exp_0_2 = EmployeeProfile.objects.filter(years_of_experience__lte=2).count()
    exp_3_5 = EmployeeProfile.objects.filter(years_of_experience__range=[3, 5]).count()
    exp_6_10 = EmployeeProfile.objects.filter(years_of_experience__range=[6, 10]).count()
    exp_10_plus = EmployeeProfile.objects.filter(years_of_experience__gt=10).count()

    # ── PERFORMANCE ANALYTICS ────────────────────────────
    from apps.performance.models import KPI, SupervisorRating, PerformanceGoal

    avg_kpi = round(KPI.objects.aggregate(avg=Avg('kpi_score'))['avg'] or 0, 1)
    avg_productivity = round(KPI.objects.aggregate(avg=Avg('productivity'))['avg'] or 0, 1)
    avg_efficiency = round(KPI.objects.aggregate(avg=Avg('efficiency'))['avg'] or 0, 1)
    avg_quality = round(KPI.objects.aggregate(avg=Avg('quality_of_work'))['avg'] or 0, 1)
    avg_collaboration = round(KPI.objects.aggregate(avg=Avg('team_collaboration'))['avg'] or 0, 1)
    avg_safety = round(KPI.objects.aggregate(avg=Avg('safety_compliance'))['avg'] or 0, 1)
    avg_attendance_kpi = round(KPI.objects.aggregate(avg=Avg('attendance_rate'))['avg'] or 0, 1)

    # ✅ FIXED: Group by employee__id (unique per worker) + filter workers only
    #           This prevents duplicate bars when a worker has multiple KPI records
    top_kpis = (
        KPI.objects
        .filter(employee__role='worker')
        .values('employee__id', 'employee__first_name', 'employee__username')
        .annotate(avg_score=Avg('kpi_score'))
        .order_by('-avg_score')[:5]
    )
    top_kpi_labels = json.dumps([
        k['employee__first_name'] or k['employee__username'] for k in top_kpis
    ])
    top_kpi_scores = json.dumps([round(float(k['avg_score']), 1) for k in top_kpis])

    # ✅ FIXED: Same fix applied to bottom performers
    bottom_kpis = (
        KPI.objects
        .filter(employee__role='worker')
        .values('employee__id', 'employee__first_name', 'employee__username')
        .annotate(avg_score=Avg('kpi_score'))
        .filter(avg_score__gt=0)
        .order_by('avg_score')[:5]
    )
    bottom_kpi_labels = json.dumps([
        k['employee__first_name'] or k['employee__username'] for k in bottom_kpis
    ])
    bottom_kpi_scores = json.dumps([round(float(k['avg_score']), 1) for k in bottom_kpis])

    goals_pending = PerformanceGoal.objects.filter(status='pending').count()
    goals_in_progress = PerformanceGoal.objects.filter(status='in_progress').count()
    goals_achieved = PerformanceGoal.objects.filter(status='achieved').count()
    goals_missed = PerformanceGoal.objects.filter(status='missed').count()
    goals_ai = PerformanceGoal.objects.filter(is_ai_suggested=True).count()
    goals_manual = PerformanceGoal.objects.filter(is_ai_suggested=False).count()

    rating_by_period = (
        SupervisorRating.objects.values('period')
        .annotate(avg=Avg('overall_score'))
        .order_by('period')[:6]
    )
    rating_period_labels = json.dumps([r['period'] for r in rating_by_period])
    rating_period_scores = json.dumps([round(r['avg'], 1) for r in rating_by_period])

    # ── PROJECT ANALYTICS ────────────────────────────────
    from apps.projects.models import Project, Task, ProjectAssignment

    projects_planning = Project.objects.filter(status='planning').count()
    projects_active = Project.objects.filter(status='active').count()
    projects_on_hold = Project.objects.filter(status='on_hold').count()
    projects_completed = Project.objects.filter(status='completed').count()
    projects_cancelled = Project.objects.filter(status='cancelled').count()

    active_projects_qs = Project.objects.filter(status='active').annotate(
        worker_count=Count('assignments', filter=Q(assignments__is_active=True))
    ).order_by('-worker_count')[:8]
    project_names = json.dumps([p.name[:20] for p in active_projects_qs])
    project_worker_counts = json.dumps([p.worker_count for p in active_projects_qs])

    tasks_pending = Task.objects.filter(status='pending').count()
    tasks_in_progress = Task.objects.filter(status='in_progress').count()
    tasks_completed = Task.objects.filter(status='completed').count()
    tasks_cancelled = Task.objects.filter(status='cancelled').count()
    tasks_overdue = Task.objects.filter(
        is_completed=False,
        due_date__lt=today
    ).exclude(status='cancelled').count()

    ai_assignments = ProjectAssignment.objects.filter(is_ai_assigned=True).count()
    manual_assignments = ProjectAssignment.objects.filter(is_ai_assigned=False).count()

    phase_dist = (
        Project.objects.filter(status='active')
        .values('phase')
        .annotate(count=Count('id'))
        .order_by('-count')
    )
    phase_labels = json.dumps([p['phase'].replace('_', ' ').title() for p in phase_dist])
    phase_counts = json.dumps([p['count'] for p in phase_dist])

    # ── RENDER ───────────────────────────────────────────
    return render(request, 'analytics/system_analytics.html', {
        'today': today,
        'total_workers': total_workers,
        'month_labels': month_labels,
        'monthly_present': json.dumps(monthly_present),
        'monthly_late': json.dumps(monthly_late),
        'monthly_absent': json.dumps(monthly_absent),
        'monthly_on_leave': json.dumps(monthly_on_leave),
        'overall_attendance_rate': overall_attendance_rate,
        'present_today': present_today,
        'late_today': late_today,
        'absent_today': absent_today,
        'on_leave_today': on_leave_today,
        'late_worker_labels': late_worker_labels,
        'late_worker_counts': late_worker_counts,
        'leave_pending': leave_pending,
        'leave_approved': leave_approved,
        'leave_denied': leave_denied,
        'leave_type_labels': leave_type_labels,
        'leave_type_counts': leave_type_counts,
        'available_workers': available_workers,
        'overloaded_workers': overloaded_workers,
        'on_leave_workers': on_leave_workers,
        'inactive_workers': inactive_workers,
        'trade_labels': trade_labels,
        'trade_counts': trade_counts,
        'exp_0_2': exp_0_2,
        'exp_3_5': exp_3_5,
        'exp_6_10': exp_6_10,
        'exp_10_plus': exp_10_plus,
        'avg_kpi': avg_kpi,
        'avg_productivity': avg_productivity,
        'avg_efficiency': avg_efficiency,
        'avg_quality': avg_quality,
        'avg_collaboration': avg_collaboration,
        'avg_safety': avg_safety,
        'avg_attendance_kpi': avg_attendance_kpi,
        'top_kpi_labels': top_kpi_labels,
        'top_kpi_scores': top_kpi_scores,
        'bottom_kpi_labels': bottom_kpi_labels,
        'bottom_kpi_scores': bottom_kpi_scores,
        'goals_pending': goals_pending,
        'goals_in_progress': goals_in_progress,
        'goals_achieved': goals_achieved,
        'goals_missed': goals_missed,
        'goals_ai': goals_ai,
        'goals_manual': goals_manual,
        'rating_period_labels': rating_period_labels,
        'rating_period_scores': rating_period_scores,
        'projects_planning': projects_planning,
        'projects_active': projects_active,
        'projects_on_hold': projects_on_hold,
        'projects_completed': projects_completed,
        'projects_cancelled': projects_cancelled,
        'project_names': project_names,
        'project_worker_counts': project_worker_counts,
        'tasks_pending': tasks_pending,
        'tasks_in_progress': tasks_in_progress,
        'tasks_completed': tasks_completed,
        'tasks_cancelled': tasks_cancelled,
        'tasks_overdue': tasks_overdue,
        'ai_assignments': ai_assignments,
        'manual_assignments': manual_assignments,
        'phase_labels': phase_labels,
        'phase_counts': phase_counts,
    })