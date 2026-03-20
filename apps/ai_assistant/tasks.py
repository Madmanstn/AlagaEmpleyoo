from celery import shared_task


@shared_task
def run_ai_assignment_task(project_id):
    """Background task for AI project assignment."""
    try:
        from apps.projects.models import Project
        from apps.ai_assistant.models import AIAssignmentLog
        from apps.ai_assistant.services import assign_employees_to_project
        from apps.accounts.models import User

        project = Project.objects.get(id=project_id)
        recommendations = assign_employees_to_project(project)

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
            except User.DoesNotExist:
                continue

        return f"AI Assignment complete for {project.name}"
    except Exception as e:
        return f"Error: {str(e)}"


@shared_task
def run_weekly_analysis():
    """Weekly background task to analyze all workers."""
    try:
        from apps.accounts.models import User
        from apps.ai_assistant.models import AIInsight
        from apps.ai_assistant.services import analyze_employee_performance

        workers = User.objects.filter(role='worker')
        for worker in workers:
            insight_text = analyze_employee_performance(worker)
            AIInsight.objects.create(
                employee=worker,
                insight_type='general',
                analysis_period='weekly',
                content=insight_text,
            )
        return f"Weekly analysis complete for {workers.count()} workers"
    except Exception as e:
        return f"Error: {str(e)}"