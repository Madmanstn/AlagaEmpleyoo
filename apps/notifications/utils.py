from .models import Notification


def send_notification(recipient, title, message,
                      notification_type='general',
                      link='', sender=None):
    """
    Helper function to create a notification.
    Use this anywhere in the system.
    """
    Notification.objects.create(
        recipient=recipient,
        sender=sender,
        notification_type=notification_type,
        title=title,
        message=message,
        link=link,
    )


def notify_overload(employee, sender=None):
    send_notification(
        recipient=employee,
        title='Workload Alert',
        message=f'Your current workload has exceeded 40 hours. Please inform your supervisor.',
        notification_type='overload',
        link='/my-profile/assignment/',
        sender=sender,
    )
    # Also notify HR managers and supervisors
    from apps.accounts.models import User
    hr_managers = User.objects.filter(role__in=['admin', 'hr_manager', 'supervisor'])
    for hr in hr_managers:
        send_notification(
            recipient=hr,
            title=f'Worker Overloaded: {employee.get_full_name()}',
            message=f'{employee.get_full_name()} is currently overloaded with work assignments.',
            notification_type='overload',
            link=f'/employees/{employee.profile.pk}/',
            sender=sender,
        )


def notify_absent(employee, date, sender=None):
    from apps.accounts.models import User
    hr_managers = User.objects.filter(role__in=['admin', 'hr_manager', 'supervisor'])
    for hr in hr_managers:
        send_notification(
            recipient=hr,
            title=f'Worker Absent: {employee.get_full_name()}',
            message=f'{employee.get_full_name()} was marked absent on {date}.',
            notification_type='absent',
            link='/attendance/',
            sender=sender,
        )


def notify_ai_assignment(recipient, worker_name,
                         project_name, match_score):
    send_notification(
        recipient=recipient,
        title='AI Assignment Suggestion',
        message=f'AI recommends {worker_name} for {project_name} with a match score of {match_score}%.',
        notification_type='ai_assignment',
        link='/ai/',
    )


def notify_worker_assigned(employee, project_name, sender=None):
    send_notification(
        recipient=employee,
        title='New Project Assignment',
        message=f'You have been assigned to {project_name}.',
        notification_type='project',
        link='/my-profile/assignment/',
        sender=sender,
    )