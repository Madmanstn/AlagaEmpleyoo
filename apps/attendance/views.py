from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from datetime import date, datetime
from .models import AttendanceRecord
from .forms import TimeInForm, TimeOutForm, AttendanceReportForm
from apps.accounts.models import User
from apps.employees.models import EmployeeProfile
import pytz


@login_required
def attendance_view(request):
    today = date.today()

    records = AttendanceRecord.objects.filter(
        date=today
    ).select_related('employee').order_by('-time_in')

    present = records.filter(status='present').count()
    late = records.filter(status='late').count()
    absent = records.filter(status='absent').count()
    on_leave = records.filter(status='on_leave').count()

    context = {
        'records': records,
        'today': today,
        'present': present,
        'late': late,
        'absent': absent,
        'on_leave': on_leave,
    }
    return render(request, 'attendance/record.html', context)


@login_required
def time_in_view(request):
    today = date.today()

    if request.method == 'POST':
        employee_id = request.POST.get('employee_id')
        notes = request.POST.get('notes', '')

        try:
            employee = User.objects.get(id=employee_id)

            existing = AttendanceRecord.objects.filter(
                employee=employee,
                date=today
            ).first()

            if existing:
                messages.warning(
                    request,
                    f'{employee.get_full_name()} already timed in today.'
                )
            else:
                now = timezone.now()
                manila = pytz.timezone('Asia/Manila')
                local_now = now.astimezone(manila)
                status = 'late' if local_now.hour > 8 or (local_now.hour == 8 and local_now.minute > 0) else 'present'

                AttendanceRecord.objects.create(
                    employee=employee,
                    date=today,
                    time_in=now,
                    status=status,
                    notes=notes,
                    recorded_by=request.user
                )
                messages.success(
                    request,
                    f'{employee.get_full_name()} timed in at {local_now.strftime("%I:%M %p")}.'
                )
        except User.DoesNotExist:
            messages.error(request, 'Worker not found.')

        return redirect('/attendance/')

    timed_in_ids = AttendanceRecord.objects.filter(
        date=today
    ).values_list('employee_id', flat=True)

    workers = User.objects.filter(
        role='worker'
    ).exclude(id__in=timed_in_ids).order_by('last_name')

    return render(request, 'attendance/time_in.html', {
        'workers': workers,
        'today': today,
    })


@login_required
def time_out_view(request, record_id):
    record = get_object_or_404(AttendanceRecord, id=record_id)

    if request.method == 'POST':
        if record.time_out:
            messages.warning(
                request,
                f'{record.employee.get_full_name()} already timed out.'
            )
        else:
            record.time_out = timezone.now()
            record.notes = request.POST.get('notes', record.notes)
            record.save()
            manila = pytz.timezone('Asia/Manila')
            local_out = record.time_out.astimezone(manila)
            messages.success(
                request,
                f'{record.employee.get_full_name()} timed out at '
                f'{local_out.strftime("%I:%M %p")}.'
            )
        return redirect('/attendance/')

    return render(request, 'attendance/time_out.html', {'record': record})


@login_required
def attendance_report_view(request):
    form = AttendanceReportForm(request.GET or None)
    records = AttendanceRecord.objects.none()
    summary = {}

    if request.GET and form.is_valid():
        date_from = form.cleaned_data['date_from']
        date_to = form.cleaned_data['date_to']
        employee_id = form.cleaned_data.get('employee')
        status = form.cleaned_data.get('status')

        records = AttendanceRecord.objects.filter(
            date__range=[date_from, date_to]
        ).select_related('employee').order_by('-date')

        if employee_id:
            records = records.filter(employee_id=employee_id)
        if status:
            records = records.filter(status=status)

        summary = {
            'total': records.count(),
            'present': records.filter(status='present').count(),
            'late': records.filter(status='late').count(),
            'absent': records.filter(status='absent').count(),
            'on_leave': records.filter(status='on_leave').count(),
        }

    return render(request, 'attendance/report.html', {
        'form': form,
        'records': records,
        'summary': summary,
    })