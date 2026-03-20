from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import KPI, SupervisorRating, PerformanceGoal
from .forms import KPIForm, SupervisorRatingForm, PerformanceGoalForm
from apps.accounts.models import User
from apps.employees.models import EmployeeProfile


@login_required
def performance_list(request):
    # Get all workers with their performance data
    profiles = EmployeeProfile.objects.filter(
        employment_status='active'
    ).select_related('user')

    context = {
        'profiles': profiles,
    }
    return render(request, 'performance/kpi_list.html', context)


@login_required
def performance_detail(request, pk):
    employee = get_object_or_404(User, pk=pk)
    kpis = KPI.objects.filter(employee=employee).order_by('-created_at')
    ratings = SupervisorRating.objects.filter(
        employee=employee
    ).order_by('-created_at')
    goals = PerformanceGoal.objects.filter(
        employee=employee
    ).order_by('-created_at')

    # Calculate averages
    avg_kpi = 0
    if kpis.exists():
        avg_kpi = round(
            sum(k.kpi_score for k in kpis) / kpis.count(), 1
        )

    avg_rating = 0
    if ratings.exists():
        avg_rating = round(
            sum(r.overall_score for r in ratings) / ratings.count(), 1
        )

    context = {
        'employee': employee,
        'kpis': kpis,
        'ratings': ratings,
        'goals': goals,
        'avg_kpi': avg_kpi,
        'avg_rating': avg_rating,
    }
    return render(request, 'performance/performance_detail.html', context)


@login_required
def rate_worker(request, pk):
    if request.user.role not in ['admin', 'hr_manager', 'supervisor']:
        messages.error(request, 'You do not have permission to rate workers.')
        return redirect('/performance/')

    employee = get_object_or_404(User, pk=pk)
    form = SupervisorRatingForm(request.POST or None)

    if request.method == 'POST':
        if form.is_valid():
            rating = form.save(commit=False)
            rating.employee = employee
            rating.supervisor = request.user
            rating.save()
            messages.success(
                request,
                f'{employee.get_full_name()} has been rated successfully.'
            )
            return redirect(f'/performance/{pk}/')
        else:
            messages.error(request, 'Please correct the errors below.')

    context = {
        'form': form,
        'employee': employee,
    }
    return render(request, 'performance/rate_worker.html', context)


@login_required
def kpi_create(request, pk):
    if not request.user.is_hr():
        messages.error(request, 'Only HR Managers can manage KPIs.')
        return redirect('/performance/')

    employee = get_object_or_404(User, pk=pk)
    form = KPIForm(request.POST or None, initial={'employee': employee})

    if request.method == 'POST':
        if form.is_valid():
            form.save()
            messages.success(request, 'KPI record added successfully.')
            return redirect(f'/performance/{pk}/')
        else:
            messages.error(request, 'Please correct the errors below.')

    return render(request, 'performance/kpi_form.html', {
        'form': form,
        'employee': employee,
    })