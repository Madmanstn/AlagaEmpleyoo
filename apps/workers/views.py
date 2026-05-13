from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import models


@login_required
def my_profile(request):
    from apps.projects.models import ProjectAssignment
    from django.db.models import Sum

    user = request.user
    try:
        profile = user.profile
    except Exception:
        profile = None

    current_workload = ProjectAssignment.objects.filter(
        employee=user,
        is_active=True
    ).aggregate(total=Sum('estimated_hours'))['total'] or 0.0

    context = {
        'profile': profile,
        'current_workload': current_workload,
    }
    return render(request, 'workers/my_profile.html', context)


@login_required
def my_attendance(request):
    from apps.attendance.models import AttendanceRecord
    from datetime import date

    today = date.today()

    records = AttendanceRecord.objects.filter(
        employee=request.user
    ).order_by('-date')

    current_month_records = records.filter(
        date__year=today.year,
        date__month=today.month
    )

    present_count = current_month_records.filter(status='present').count()
    late_count = current_month_records.filter(status='late').count()
    absent_count = current_month_records.filter(status='absent').count()
    total_days = current_month_records.count()

    attendance_rate = 0
    if total_days > 0:
        attendance_rate = round((present_count / total_days) * 100, 1)

    context = {
        'records': records[:30],
        'present_count': present_count,
        'late_count': late_count,
        'absent_count': absent_count,
        'total_days': total_days,
        'attendance_rate': attendance_rate,
        'current_month': today.strftime('%B %Y'),
    }
    return render(request, 'workers/my_attendance.html', context)


@login_required
def my_performance(request):
    from apps.performance.models import KPI, SupervisorRating, PerformanceGoal

    user = request.user

    kpis = KPI.objects.filter(employee=user).order_by('-created_at')
    ratings = SupervisorRating.objects.filter(employee=user).order_by('-created_at')
    goals = PerformanceGoal.objects.filter(employee=user).order_by('-created_at')

    avg_kpi = 0
    if kpis.exists():
        avg_kpi = round(sum(k.kpi_score for k in kpis) / kpis.count(), 1)

    avg_rating = 0
    if ratings.exists():
        avg_rating = round(sum(r.overall_score for r in ratings) / ratings.count(), 1)

    # ✅ Per-metric averages — same as HR view so numbers match
    metric_avgs = {
        'productivity': 0,
        'efficiency': 0,
        'attendance_rate': 0,
        'quality_of_work': 0,
        'team_collaboration': 0,
        'safety_compliance': 0,
    }
    if kpis.exists():
        count = kpis.count()
        for key in metric_avgs:
            metric_avgs[key] = round(
                sum(getattr(k, key) for k in kpis) / count, 1
            )

    context = {
        'kpis': kpis,
        'ratings': ratings,
        'goals': goals,
        'avg_kpi': avg_kpi,
        'avg_rating': avg_rating,
        'metric_avgs': metric_avgs,
    }
    return render(request, 'workers/my_performance.html', context)


@login_required
def my_assignment(request):
    from apps.projects.models import ProjectAssignment

    user = request.user

    assignments = ProjectAssignment.objects.filter(
        employee=user,
        is_active=True
    ).exclude(
        project__status__in=['completed', 'cancelled']
    ).select_related('project')

    past_assignments = ProjectAssignment.objects.filter(
        employee=user
    ).filter(
        models.Q(is_active=False) |
        models.Q(project__status__in=['completed', 'cancelled'])
    ).select_related('project').order_by('-assigned_date')[:5]

    context = {
        'assignments': assignments,
        'past_assignments': past_assignments,
    }
    return render(request, 'workers/my_assignment.html', context)


@login_required
def my_tasks(request):
    from apps.projects.models import Task

    user = request.user

    pending_tasks = Task.objects.filter(
        assigned_to=user,
        is_completed=False
    ).select_related('project').order_by('due_date')

    completed_tasks = Task.objects.filter(
        assigned_to=user,
        is_completed=True
    ).select_related('project').order_by('-updated_at')[:10]

    context = {
        'pending_tasks': pending_tasks,
        'completed_tasks': completed_tasks,
        'pending_count': pending_tasks.count(),
        'completed_count': Task.objects.filter(
            assigned_to=user,
            is_completed=True
        ).count(),
    }
    return render(request, 'workers/my_tasks.html', context)


@login_required
def complete_task(request, task_id):
    from apps.projects.models import Task

    task = get_object_or_404(Task, id=task_id, assigned_to=request.user)

    if request.method == 'POST':
        task.is_completed = True
        task.status = 'completed'
        task.save()
        messages.success(request, f'Task "{task.title}" marked as completed!')
    return redirect('/my-profile/tasks/')


@login_required
def my_skills(request):
    user = request.user

    try:
        profile = user.profile
        skills = profile.skills.all().order_by('category', 'name')
    except Exception:
        skills = []

    skills_by_category = {}
    for skill in skills:
        category = skill.category or 'General'
        skills_by_category.setdefault(category, []).append(skill)

    context = {
        'skills': skills,
        'skills_by_category': skills_by_category,
        'skills_count': len(skills) if isinstance(skills, list) else skills.count(),
    }
    return render(request, 'workers/my_skills.html', context)