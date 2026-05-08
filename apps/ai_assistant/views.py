import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import AIAssignmentLog, AIInsight
from .services import (
    assign_employees_to_project,
    analyze_employee_performance,
    check_workload_balance
)
from apps.projects.models import Project
from apps.accounts.models import User
from apps.projects.models import ProjectAssignment


@login_required
def ai_dashboard(request):
    if not request.user.is_hr():
        messages.error(request, 'Access denied.')
        return redirect('/dashboard/')

    selected_project_id = request.GET.get('project')
    selected_project = None

    recent_logs = AIAssignmentLog.objects.select_related(
        'project', 'recommended_employee'
    ).order_by('-created_at')

    if selected_project_id:
        try:
            selected_project = Project.objects.get(id=selected_project_id)
            pending_logs = recent_logs.filter(
                project=selected_project,
                status='pending'
            )
        except Project.DoesNotExist:
            pending_logs = recent_logs.filter(status='pending')
    else:
        pending_logs = recent_logs.filter(status='pending')

    recent_insights = AIInsight.objects.select_related(
        'employee'
    ).order_by('-created_at')[:10]

    active_projects = Project.objects.filter(status='active')

    context = {
        'pending_logs': pending_logs,
        'recent_insights': recent_insights,
        'active_projects': active_projects,
        'selected_project': selected_project,
        'pending_count': AIAssignmentLog.objects.filter(
            status='pending'
        ).count(),
    }
    return render(request, 'ai_assistant/recommendations.html', context)


@login_required
def run_ai_assignment(request, project_id):
    if not request.user.is_hr():
        messages.error(request, 'Access denied.')
        return redirect('/ai/')

    project = get_object_or_404(Project, id=project_id)

    already_has_recommendations = AIAssignmentLog.objects.filter(
        project=project,
        status='pending'
    ).exists()

    if already_has_recommendations:
        messages.info(
            request,
            f'AI recommendations for "{project.name}" already exist. '
            f'Please review or reject them first.'
        )
        return redirect(f'/ai/?project={project.id}')

    recommendations = assign_employees_to_project(project)

    if not recommendations:
        messages.warning(
            request,
            'AI could not generate recommendations. '
            'Check if there are available workers.'
        )
        return redirect(f'/ai/?project={project.id}')

    created = 0
    for rec in recommendations:
        try:
            employee = User.objects.get(id=rec['employee_id'])
            AIAssignmentLog.objects.create(
                project=project,
                recommended_employee=employee,
                match_score=rec.get('match_score', 0),
                ai_rationale=rec.get('rationale', ''),
                factors_used=rec,
            )
            created += 1
        except User.DoesNotExist:
            continue

    messages.success(
        request,
        f'AI generated {created} recommendation(s) for "{project.name}".'
    )
    return redirect(f'/ai/?project={project.id}')


@login_required
def accept_recommendation(request, log_id):
    if not request.user.is_hr():
        messages.error(request, 'Access denied.')
        return redirect('/ai/')

    log = get_object_or_404(AIAssignmentLog, id=log_id)

    if request.method == 'POST':
        ProjectAssignment.objects.get_or_create(
            project=log.project,
            employee=log.recommended_employee,
            defaults={
                'assigned_by': request.user,
                'ai_match_score': log.match_score,
                'ai_rationale': log.ai_rationale,
                'is_ai_assigned': True,
                'role': 'AI Assigned',
            }
        )
        log.status = 'accepted'
        log.reviewed_by = request.user
        log.save()

        from apps.notifications.utils import notify_worker_assigned
        notify_worker_assigned(
            employee=log.recommended_employee,
            project_name=log.project.name,
            sender=request.user
        )

        messages.success(
            request,
            f'{log.recommended_employee.get_full_name()} '
            f'assigned to {log.project.name}.'
        )
    return redirect(f'/ai/?project={log.project.id}')


@login_required
def reject_recommendation(request, log_id):
    if not request.user.is_hr():
        messages.error(request, 'Access denied.')
        return redirect('/ai/')

    log = get_object_or_404(AIAssignmentLog, id=log_id)
    project_id = log.project.id
    log.status = 'rejected'
    log.reviewed_by = request.user
    log.save()
    messages.warning(
        request,
        f'Recommendation for {log.recommended_employee.get_full_name()} rejected.'
    )
    return redirect(f'/ai/?project={project_id}')


@login_required
def analyze_worker(request, worker_id):
    if not request.user.is_hr():
        messages.error(request, 'Access denied.')
        return redirect('/ai/')

    worker = get_object_or_404(User, id=worker_id)

    if request.method == 'POST':
        insight_text = analyze_employee_performance(worker)
        AIInsight.objects.create(
            employee=worker,
            insight_type='general',
            analysis_period='manual',
            content=insight_text,
        )
        messages.success(
            request,
            f'AI analysis complete for {worker.get_full_name()}.'
        )
    return redirect('/ai/')


@login_required
def generate_all_insights(request):
    if not request.user.is_hr():
        messages.error(request, 'Access denied.')
        return redirect('/ai/')

    if request.method == 'POST':
        workers = list(User.objects.filter(role='worker'))

        def analyze_one(worker):
            insight_text = analyze_employee_performance(worker)
            AIInsight.objects.create(
                employee=worker,
                insight_type='general',
                analysis_period='manual',
                content=insight_text,
            )
            return worker.get_full_name()

        count = 0
        with ThreadPoolExecutor(max_workers=5) as executor:
            futures = [executor.submit(analyze_one, w) for w in workers]
            for future in as_completed(futures):
                try:
                    future.result()
                    count += 1
                except Exception as e:
                    print(f"Insight error: {e}")

        messages.success(
            request,
            f'AI insights generated for {count} worker(s).'
        )

    return redirect('/ai/')