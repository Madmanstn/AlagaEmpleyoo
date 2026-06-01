import json
from django.shortcuts import get_object_or_404, redirect
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import StreamingHttpResponse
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
    """Legacy POST endpoint — kept for fallback."""
    if not request.user.is_hr():
        messages.error(request, 'Access denied.')
        return redirect('/ai/')
    return redirect('/ai/')


@login_required
def stream_insights(request):
    """
    SSE endpoint — streams one JSON event per worker as insights are generated.
    Each event: data: {"name": "...", "type": "...", "period": "...",
                       "preview": "...", "full": "...", "date": "..."}
    """
    if not request.user.is_hr():
        return StreamingHttpResponse(
            'data: {"error": "Access denied"}\n\n',
            content_type='text/event-stream'
        )

    def event_stream():
        workers = list(User.objects.filter(role='worker'))
        total = len(workers)

        # Send total count first so JS can show a progress bar
        yield f'data: {json.dumps({"type": "start", "total": total})}\n\n'

        for i, worker in enumerate(workers, 1):
            try:
                insight_text = analyze_employee_performance(worker)
                insight = AIInsight.objects.create(
                    employee=worker,
                    insight_type='general',
                    analysis_period='manual',
                    content=insight_text,
                )
                payload = {
                    'type': 'insight',
                    'id': insight.id,
                    'name': worker.get_full_name(),
                    'insight_type': insight.get_insight_type_display(),
                    'period': insight.analysis_period,
                    'preview': insight_text[:100] + '…' if len(insight_text) > 100 else insight_text,
                    'full': insight_text,
                    'date': insight.created_at.strftime('%b %d, %Y'),
                    'progress': i,
                }
            except Exception as e:
                payload = {
                    'type': 'error',
                    'name': worker.get_full_name(),
                    'message': str(e),
                    'progress': i,
                }

            yield f'data: {json.dumps(payload)}\n\n'

        yield f'data: {json.dumps({"type": "done", "total": total})}\n\n'

    response = StreamingHttpResponse(
        event_stream(),
        content_type='text/event-stream'
    )
    response['Cache-Control'] = 'no-cache'
    response['X-Accel-Buffering'] = 'no'  # Disables Nginx buffering
    return response