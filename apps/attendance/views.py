from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from datetime import date, timedelta
from .models import AttendanceRecord, LeaveRequest
from .forms import (
    TimeInForm, TimeOutForm,
    AttendanceReportForm,
    LeaveRequestForm, LeaveReviewForm
)
from apps.accounts.models import User
from apps.employees.models import EmployeeProfile
from apps.accounts.decorators import not_worker, supervisor_required
import pytz


# ─── ATTENDANCE LIST ──────────────────────────────
@login_required
@not_worker
def attendance_view(request):
    today = date.today()

    records = AttendanceRecord.objects.filter(
        date=today
    ).select_related('employee').order_by('-time_in')

    present = records.filter(status='present').count()
    late = records.filter(status='late').count()
    absent = records.filter(status='absent').count()
    on_leave = records.filter(status='on_leave').count()

    timed_in_ids = records.values_list('employee_id', flat=True)
    not_timed_in = User.objects.filter(
        role='worker'
    ).exclude(id__in=timed_in_ids)

    context = {
        'records': records,
        'today': today,
        'present': present,
        'late': late,
        'absent': absent,
        'on_leave': on_leave,
        'not_timed_in': not_timed_in,
    }
    return render(request, 'attendance/record.html', context)


# ─── TIME IN ──────────────────────────────────────
@login_required
@supervisor_required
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
                status = 'late' if (
                    local_now.hour > 9 or
                    (local_now.hour == 9 and local_now.minute > 0)
                ) else 'present'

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
                    f'{employee.get_full_name()} timed in at '
                    f'{local_now.strftime("%I:%M %p")}.'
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


# ─── TIME OUT ─────────────────────────────────────
@login_required
@supervisor_required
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

    return render(
        request,
        'attendance/time_out.html',
        {'record': record}
    )


# ─── ATTENDANCE REPORT ────────────────────────────
@login_required
@not_worker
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

# ─── WORKER SUBMITS LEAVE REQUEST ─────────────────
@login_required
def leave_request_create(request):
    form = LeaveRequestForm(request.POST or None)

    if request.method == 'POST':
        if form.is_valid():
            leave = form.save(commit=False)
            leave.employee = request.user
            leave.save()

          
            try:
                from apps.notifications.utils import send_notification
                recipients = User.objects.filter(
                    role__in=['admin', 'hr_manager', 'supervisor']
                )
                for recipient in recipients:
                    send_notification(
                        recipient=recipient,
                        title=f'Leave Request: {request.user.get_full_name()}',
                        message=(
                            f'{request.user.get_full_name()} submitted a '
                            f'{leave.get_leave_type_display()} request '
                            f'from {leave.start_date} to {leave.end_date}.'
                        ),
                        notification_type='general',
                        link='/attendance/leaves/',
                        sender=request.user
                    )
            except Exception as e:
                print(f"Notification error: {e}")

            messages.success(
                request,
                'Leave request submitted successfully. '
                'HR will review your request.'
            )
            return redirect('/attendance/my-leaves/')
        else:
            messages.error(
                request,
                'Please correct the errors below.'
            )

    return render(
        request,
        'attendance/leave_request.html',
        {'form': form}
    )

# ─── WORKER VIEWS OWN LEAVE REQUESTS ──────────────
@login_required
def my_leave_requests(request):
    leaves = LeaveRequest.objects.filter(
        employee=request.user
    ).order_by('-created_at')

    context = {
        'leaves': leaves,
        'pending_count': leaves.filter(status='pending').count(),
        'approved_count': leaves.filter(status='approved').count(),
        'denied_count': leaves.filter(status='denied').count(),
    }
    return render(
        request,
        'attendance/my_leave.html',
        context
    )


# ─── WORKER VIEWS SINGLE LEAVE DETAIL ─────────────
@login_required
def leave_detail(request, pk):
    leave = get_object_or_404(LeaveRequest, pk=pk, employee=request.user)
    return render(request, 'attendance/leave_detail.html', {'leave': leave})


# ─── HR VIEWS ALL LEAVE REQUESTS ──────────────────
@login_required
@not_worker
def leave_list(request):
    leaves = LeaveRequest.objects.all().select_related(
        'employee', 'reviewed_by'
    ).order_by('-created_at')

    status_filter = request.GET.get('status', '')
    if status_filter:
        leaves = leaves.filter(status=status_filter)

    context = {
        'leaves': leaves,
        'status_filter': status_filter,
        'pending_count': LeaveRequest.objects.filter(
            status='pending'
        ).count(),
    }
    return render(
        request,
        'attendance/leave_list.html',
        context
    )


# ─── HR REVIEWS LEAVE REQUEST ─────────────────────
# ─── HR/SUPERVISOR VIEWS ALL LEAVE REQUESTS ───────
@login_required
def leave_list(request):
    # ✅ Allow supervisors too
    if request.user.role not in ['admin', 'hr_manager', 'supervisor']:
        messages.error(request, 'Access denied.')
        return redirect('/dashboard/')

    leaves = LeaveRequest.objects.all().select_related(
        'employee', 'reviewed_by'
    ).order_by('-created_at')

    status_filter = request.GET.get('status', '')
    if status_filter:
        leaves = leaves.filter(status=status_filter)

    context = {
        'leaves': leaves,
        'status_filter': status_filter,
        'pending_count': LeaveRequest.objects.filter(
            status='pending'
        ).count(),
    }
    return render(
        request,
        'attendance/leave_list.html',
        context
    )


# ─── HR/SUPERVISOR REVIEWS LEAVE REQUEST ──────────
@login_required
def leave_review(request, pk):
    # ✅ Allow supervisors too
    if request.user.role not in ['admin', 'hr_manager', 'supervisor']:
        messages.error(request, 'Access denied.')
        return redirect('/dashboard/')

    leave = get_object_or_404(LeaveRequest, pk=pk)
    form = LeaveReviewForm(request.POST or None, instance=leave)

    if request.method == 'POST':
        if form.is_valid():
            reviewed = form.save(commit=False)
            reviewed.reviewed_by = request.user
            reviewed.save()

            today = date.today()

            if reviewed.status == 'approved':
                from datetime import timedelta
                current = reviewed.start_date
                while current <= reviewed.end_date:
                    AttendanceRecord.objects.get_or_create(
                        employee=reviewed.employee,
                        date=current,
                        defaults={
                            'status': 'on_leave',
                            'recorded_by': request.user,
                        }
                    )
                    current += timedelta(days=1)

            if reviewed.start_date <= today <= reviewed.end_date:
                    try:
                        profile = reviewed.employee.profile
                        profile.employment_status = 'on_leave'
                        profile.save()
                    except Exception:
                        pass

            elif reviewed.status == 'denied':
                if reviewed.start_date <= today <= reviewed.end_date:
                    try:
                        profile = reviewed.employee.profile
                        if profile.employment_status == 'on_leave':
                            profile.employment_status = 'active'
                            profile.save()
                    except Exception:
                        pass


            try:
                from apps.notifications.utils import send_notification
                send_notification(
                    recipient=reviewed.employee,
                    title=f'Leave Request {reviewed.status.capitalize()}',
                    message=(
                        f'Your {reviewed.get_leave_type_display()} request '
                        f'from {reviewed.start_date} to {reviewed.end_date} '
                        f'has been {reviewed.status} by '
                        f'{request.user.get_full_name()}.'
                    ),
                    notification_type='general',
                    link='/attendance/my-leaves/',
                    sender=request.user
                )
            except Exception:
                pass

            messages.success(
                request,
                f'Leave request has been {reviewed.status}.'
            )
            return redirect('/attendance/leaves/')

    return render(request, 'attendance/leave_review.html', {
        'leave': leave,
        'form': form,
    })


# ─── MARK SINGLE WORKER ABSENT ────────────────────
@login_required
@supervisor_required
def mark_absent(request, worker_id):
    if request.method == 'POST':
        today = date.today()
        try:
            worker = User.objects.get(id=worker_id)

            existing = AttendanceRecord.objects.filter(
                employee=worker,
                date=today
            ).first()

            if existing:
                messages.warning(
                    request,
                    f'{worker.get_full_name()} '
                    f'already has an attendance record today '
                    f'({existing.status}).'
                )
            else:
                AttendanceRecord.objects.create(
                    employee=worker,
                    date=today,
                    status='absent',
                    recorded_by=request.user
                )
                messages.success(
                    request,
                    f'{worker.get_full_name()} marked as Absent.'
                )
        except User.DoesNotExist:
            messages.error(request, 'Worker not found.')

    return redirect('/attendance/')


# ─── MARK ALL NOT TIMED IN AS ABSENT ──────────────
@login_required
@supervisor_required
def mark_absent_all(request):
    if request.method == 'POST':
        today = date.today()

        timed_in_ids = AttendanceRecord.objects.filter(
            date=today
        ).values_list('employee_id', flat=True)

        absent_workers = User.objects.filter(
            role='worker'
        ).exclude(id__in=timed_in_ids)

        count = 0
        for worker in absent_workers:
            AttendanceRecord.objects.create(
                employee=worker,
                date=today,
                status='absent',
                recorded_by=request.user
            )
            count += 1

            try:
                from apps.notifications.utils import send_notification
                send_notification(
                    recipient=worker,
                    title='Attendance: Marked Absent',
                    message=f'You were marked absent on {today}. '
                            f'Please contact your supervisor if this is incorrect.',
                    notification_type='absent',
                    link='/my-profile/attendance/',
                    sender=request.user
                )
            except Exception:
                pass

        if count > 0:
            messages.success(
                request,
                f'{count} worker(s) marked as Absent for today.'
            )
        else:
            messages.info(
                request,
                'All workers already have attendance records for today.'
            )

    return redirect('/attendance/')