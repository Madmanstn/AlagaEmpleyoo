from django.db import models
from apps.accounts.models import User


class Notification(models.Model):

    TYPE_CHOICES = [
        ('overload', 'Worker Overloaded'),
        ('absent', 'Worker Absent'),
        ('late', 'Worker Late'),
        ('available', 'Worker Available'),
        ('ai_assignment', 'AI Assignment Suggestion'),
        ('performance', 'Performance Alert'),
        ('project', 'Project Update'),
        ('general', 'General'),
    ]

    recipient = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='notifications'
    )
    sender = models.ForeignKey(
        User,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='sent_notifications'
    )
    notification_type = models.CharField(
        max_length=20,
        choices=TYPE_CHOICES,
        default='general'
    )
    title = models.CharField(max_length=200)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    link = models.CharField(
        max_length=200,
        blank=True,
        help_text='URL to redirect when clicked'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} → {self.recipient.get_full_name()}"

    def mark_as_read(self):
        self.is_read = True
        self.save()