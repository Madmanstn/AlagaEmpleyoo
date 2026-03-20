from django.db import models
from apps.accounts.models import User
from apps.projects.models import Project


class AIAssignmentLog(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
    ]

    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name='ai_assignment_logs'
    )
    recommended_employee = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='ai_recommendations'
    )
    match_score = models.FloatField(default=0.0)
    ai_rationale = models.TextField(blank=True)
    factors_used = models.JSONField(default=True)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    reviewed_by = models.ForeignKey(
        User,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='ai_reviews'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"AI: {self.recommended_employee.get_full_name()} → {self.project.name} ({self.match_score}%)"


class AIInsight(models.Model):
    TYPE_CHOICES = [
        ('performance', 'Performance Analysis'),
        ('attendance', 'Attendance Analysis'),
        ('workload', 'Workload Analysis'),
        ('general', 'General Insight'),
    ]

    employee = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='ai_insights'
    )
    insight_type = models.CharField(
        max_length=20,
        choices=TYPE_CHOICES,
        default='general'
    )
    analysis_period = models.CharField(
        max_length=50,
        blank=True
    )
    content = models.TextField(blank=True)
    risk_flags = models.JSONField(default=True)
    recommendation = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"AI Insight: {self.employee.get_full_name()} - {self.insight_type}"