from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Project, ProjectAssignment, Task
from .forms import ProjectForm, ProjectAssignmentForm, TaskForm
from apps.employees.models import EmployeeProfile


@login_required
def project_list(request):
    status_filter = request.GET.get('status', '')
    projects = Project.objects.all()

    if status_filter:
        projects = projects.filter(status=status_filter)

    context = {
        'projects': projects,
        'status_filter': status_filter,
        'status_choices': Project.STATUS_CHOICES,
        'active_count': Project.objects.filter(status='active').count(),
        'planning_count': Project.objects.filter(status='planning').count(),
        'completed_count': Project.objects.filter(status='completed').count(),
    }
    return render(request, 'projects/list.html', context)


@login_required
def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk)
    assignments = project.assignments.filter(
        is_active=True
    ).select_related('employee')
    tasks = project.tasks.all().order_by('due_date')

    task_form = TaskForm(project=project)

    context = {
        'project': project,
        'assignments': assignments,
        'tasks': tasks,
        'task_form': task_form,
    }
    return render(request, 'projects/detail.html', context)


@login_required
def project_create(request):
    if not request.user.is_hr():
        messages.error(request, 'Only HR Managers can create projects.')
        return redirect('/projects/')

    form = ProjectForm(request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            project = form.save(commit=False)
            project.created_by = request.user
            project.save()
            form.save_m2m()
            messages.success(
                request,
                f'Project "{project.name}" created successfully.'
            )
            return redirect(f'/projects/{project.pk}/')
        else:
            messages.error(request, 'Please correct the errors below.')

    return render(request, 'projects/create.html', {'form': form})


@login_required
def project_edit(request, pk):
    if not request.user.is_hr():
        messages.error(request, 'Only HR Managers can edit projects.')
        return redirect('/projects/')

    project = get_object_or_404(Project, pk=pk)
    form = ProjectForm(request.POST or None, instance=project)

    if request.method == 'POST':
        if form.is_valid():
            form.save()
            messages.success(
                request,
                f'Project "{project.name}" updated successfully.'
            )
            return redirect(f'/projects/{project.pk}/')
        else:
            messages.error(request, 'Please correct the errors below.')

    return render(request, 'projects/edit.html', {
        'form': form,
        'project': project,
    })


@login_required
def project_assign(request, pk):
    if request.user.role not in ['admin', 'hr_manager']:
        messages.error(request, 'Only HR Managers can assign workers.')
        return redirect(f'/projects/{pk}/')

    project = get_object_or_404(Project, pk=pk)
    form = ProjectAssignmentForm(request.POST or None)

    if request.method == 'POST':
        if form.is_valid():
            assignment = form.save(commit=False)
            assignment.project = project
            assignment.assigned_by = request.user
            assignment.save()
            messages.success(
                request,
                f'{assignment.employee.get_full_name()} assigned to {project.name}.'
            )
            return redirect(f'/projects/{pk}/')
        else:
            messages.error(request, 'Please correct the errors below.')

    assigned_ids = project.assignments.filter(
        is_active=True
    ).values_list('employee_id', flat=True)
    available_workers = EmployeeProfile.objects.filter(
        is_available=True,
        employment_status='active'
    ).exclude(user_id__in=assigned_ids)

    return render(request, 'projects/assign.html', {
        'form': form,
        'project': project,
        'available_workers': available_workers,
    })


@login_required
def project_unassign(request, pk, assignment_id):
    if not request.user.is_hr():
        messages.error(request, 'Only HR Managers can remove assignments.')
        return redirect(f'/projects/{pk}/')

    assignment = get_object_or_404(ProjectAssignment, id=assignment_id)
    assignment.is_active = False
    assignment.save()
    messages.success(
        request,
        f'{assignment.employee.get_full_name()} removed from project.'
    )
    return redirect(f'/projects/{pk}/')


@login_required
def task_create(request, pk):
    project = get_object_or_404(Project, pk=pk)

    if request.method == 'POST':
        form = TaskForm(project=project, data=request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.project = project
            if not task.status:
                task.status = 'pending'
            task.save()
            messages.success(
                request,
                f'Task "{task.title}" added successfully.'
            )
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')

    return redirect(f'/projects/{pk}/')


@login_required
def task_complete(request, pk, task_id):
    task = get_object_or_404(Task, id=task_id)
    task.is_completed = True
    task.status = 'completed'
    task.save()
    messages.success(request, f'Task "{task.title}" marked as completed.')
    return redirect(f'/projects/{pk}/')