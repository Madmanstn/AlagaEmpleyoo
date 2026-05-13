from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from apps.accounts.models import User
from .models import EmployeeProfile, Department, Skill
from .forms import EmployeeCreateForm, EmployeeUpdateForm


@login_required
def employee_list(request):
    profiles = EmployeeProfile.objects.filter(
        employment_status='active',
        user__role='worker'
    ).select_related('user', 'department')

    trade_filter = request.GET.get('trade', '')
    if trade_filter:
        profiles = profiles.filter(trade=trade_filter)

    available_filter = request.GET.get('available', '')
    if available_filter == 'yes':
        profiles = profiles.filter(is_available=True)

    search = request.GET.get('search', '')
    if search:
        profiles = profiles.filter(
            Q(user__first_name__icontains=search) |
            Q(user__last_name__icontains=search)
        )

    total_workers = EmployeeProfile.objects.filter(
        employment_status='active',
        user__role='worker'
    ).count()

    available_count = EmployeeProfile.objects.filter(
        is_available=True,
        employment_status='active',
        user__role='worker'
    ).count()

    context = {
        'profiles': profiles,
        'trade_choices': EmployeeProfile.TRADE_CHOICES,
        'trade_filter': trade_filter,
        'total_workers': total_workers,
        'available_count': available_count,
        'assigned_count': EmployeeProfile.objects.filter(
            is_available=False,
            employment_status='active',
            user__role='worker'
        ).count(),
    }
    return render(request, 'employees/list.html', context)


@login_required
def employee_detail(request, pk):
    profile = get_object_or_404(EmployeeProfile, pk=pk)

    try:
        from apps.attendance.models import AttendanceRecord
        recent_attendance = AttendanceRecord.objects.filter(
            employee=profile.user
        ).order_by('-date')[:7]
    except Exception:
        recent_attendance = []

    context = {
        'profile': profile,
        'attendance_rate': profile.get_attendance_rate(),
        'performance_score': profile.get_performance_score(),
        'recent_attendance': recent_attendance,
    }
    return render(request, 'employees/detail.html', context)


import random
import string

def generate_employee_id():
    while True:
        random_part = ''.join(random.choices(string.digits, k=4))
        emp_id = f'EMP-{random_part}'
        if not EmployeeProfile.objects.filter(
            employee_id=emp_id
        ).exists():
            return emp_id


@login_required
def employee_create(request):
    if not request.user.is_hr():
        messages.error(
            request,
            'You do not have permission to add workers.'
        )
        return redirect('/employees/')

    form = EmployeeCreateForm(request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            user = User.objects.create_user(
                username=form.cleaned_data['username'],
                email=form.cleaned_data['email'],
                first_name=form.cleaned_data['first_name'],
                last_name=form.cleaned_data['last_name'],
                password=form.cleaned_data['password'],
                role='worker'
            )
            profile = form.save(commit=False)
            profile.user = user
            profile.employee_id = generate_employee_id()
            profile.save()
            form.save_m2m()
            messages.success(
                request,
                f'Worker {user.get_full_name()} added successfully.'
            )
            return redirect('/employees/')
        else:
            messages.error(
                request,
                'Please correct the errors below.'
            )

    return render(
        request,
        'employees/create.html',
        {'form': form}
    )


@login_required
def employee_update(request, pk):
    if not request.user.is_hr():
        messages.error(
            request,
            'You do not have permission to edit workers.'
        )
        return redirect('/employees/')

    profile = get_object_or_404(EmployeeProfile, pk=pk)
    form = EmployeeUpdateForm(
        request.POST or None,
        instance=profile
    )

    if request.method == 'POST':
        if form.is_valid():
            form.save()
            messages.success(
                request,
                'Worker updated successfully.'
            )
            return redirect(f'/employees/{pk}/')
        else:
            messages.error(
                request,
                'Please correct the errors below.'
            )

    return render(request, 'employees/update.html', {
        'form': form,
        'profile': profile
    })


@login_required
def employee_delete(request, pk):
    if not request.user.is_hr():
        messages.error(
            request,
            'You do not have permission.'
        )
        return redirect('/employees/')

    profile = get_object_or_404(EmployeeProfile, pk=pk)

    if request.method == 'POST':
        profile.employment_status = 'terminated'
        profile.is_available = False
        profile.save()
        messages.success(
            request,
            f'{profile.user.get_full_name()} has been deactivated.'
        )
        return redirect('/employees/')

    return render(
        request,
        'employees/delete.html',
        {'profile': profile}
    )