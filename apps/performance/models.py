from django.db import models
from apps.accounts.models import User


# ─── KPI ──────────────────────────────────────────────
class KPI(models.Model):
    employee = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='kpis'
    )
    period = models.CharField(
        max_length=20,
        help_text='e.g. 2025-Q1, 2025-March'
    )
    tasks_completed = models.IntegerField(default=0)
    tasks_total = models.IntegerField(default=0)
    kpi_score = models.FloatField(default=0.0)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        unique_together = ['employee', 'period']

    def __str__(self):
        return f"{self.employee.get_full_name()} - {self.period}"

    def save(self, *args, **kwargs):
        # Auto-compute KPI score from tasks
        if self.tasks_total > 0:
            self.kpi_score = round(
                (self.tasks_completed / self.tasks_total) * 100, 1
            )
        super().save(*args, **kwargs)


# ─── SUPERVISOR RATING ────────────────────────────────
class SupervisorRating(models.Model):
    employee = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='ratings_received'
    )
    supervisor = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='ratings_given'
    )
    period = models.CharField(max_length=20)

    # Rating criteria (1-10)
    efficiency = models.IntegerField(default=0)
    quality = models.IntegerField(default=0)
    collaboration = models.IntegerField(default=0)
    punctuality = models.IntegerField(default=0)
    safety_compliance = models.IntegerField(
        default=0,
        help_text='Construction-specific: follows safety rules'
    )

    overall_score = models.FloatField(default=0.0)
    comments = models.TextField(blank=True)
    ai_summary = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        unique_together = ['employee', 'supervisor', 'period']

    def __str__(self):
        return f"{self.employee.get_full_name()} rated by {self.supervisor.get_full_name()} - {self.period}"

    def save(self, *args, **kwargs):
        # Auto-compute overall score
        scores = [
            self.efficiency,
            self.quality,
            self.collaboration,
            self.punctuality,
            self.safety_compliance,
        ]
        self.overall_score = round(sum(scores) / len(scores), 1)
        super().save(*args, **kwargs)


# ─── PERFORMANCE GOAL ─────────────────────────────────
class PerformanceGoal(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('achieved', 'Achieved'),
        ('missed', 'Missed'),
    ]

    employee = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='goals'
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    target_date = models.DateField()
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    is_ai_suggested = models.BooleanField(default=False)
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='goals_created'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.employee.get_full_name()} - {self.title}"