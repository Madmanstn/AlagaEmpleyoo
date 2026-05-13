def notification_count(request):
    if request.user.is_authenticated:
        from .models import Notification
        count = Notification.objects.filter(
            recipient=request.user,
            is_read=False
        ).count()

        pending_leaves = 0
        # ✅ HR Managers AND Supervisors see pending count
        if request.user.role in ['admin', 'hr_manager', 'supervisor']:
            try:
                from apps.attendance.models import LeaveRequest
                pending_leaves = LeaveRequest.objects.filter(
                    status='pending'
                ).count()
            except Exception:
                pass

        return {
            'unread_notifications_count': count,
            'pending_leaves_count': pending_leaves,
        }
    return {
        'unread_notifications_count': 0,
        'pending_leaves_count': 0,
    }