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

    # Multi-metric KPI fields (0–100 scale)
    productivity = models.FloatField(default=0.0, help_text='Tasks completed vs target (0–100)')
    efficiency = models.FloatField(default=0.0, help_text='Output quality relative to time/resources (0–100)')
    attendance_rate = models.FloatField(default=0.0, help_text='Attendance percentage (0–100); auto-filled if left 0')
    quality_of_work = models.FloatField(default=0.0, help_text='Work quality score (0–100)')
    team_collaboration = models.FloatField(default=0.0, help_text='Collaboration / teamwork score (0–100)')
    safety_compliance = models.FloatField(default=0.0, help_text='Safety rule adherence (0–100)')

    # Overall computed score (weighted average of all 6 metrics)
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
        # Auto-fill attendance_rate from attendance records if not provided
        if self.attendance_rate == 0.0:
            try:
                from apps.employees.models import EmployeeProfile
                profile = EmployeeProfile.objects.get(user=self.employee)
                self.attendance_rate = profile.get_attendance_rate()
            except Exception:
                pass

        # Weighted average of all 6 metrics (only count non-zero ones)
        metrics = [
            self.productivity,
            self.efficiency,
            self.attendance_rate,
            self.quality_of_work,
            self.team_collaboration,
            self.safety_compliance,
        ]
        filled = [m for m in metrics if m > 0]
        self.kpi_score = round(sum(filled) / len(filled), 1) if filled else 0.0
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

    # Rating criteria (1–10)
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
        return (
            f"{self.employee.get_full_name()} rated by "
            f"{self.supervisor.get_full_name()} - {self.period}"
        )

    def save(self, *args, **kwargs):
        # Compute overall_score from the 5 rating fields
        scores = [
            self.efficiency,
            self.quality,
            self.collaboration,
            self.punctuality,
            self.safety_compliance,
        ]
        self.overall_score = round(sum(scores) / len(scores), 1)
        super().save(*args, **kwargs)

        # ── Auto-create or update KPI from this rating ──
        efficiency_kpi      = round(self.efficiency * 10, 1)
        quality_kpi         = round(self.quality * 10, 1)
        collaboration_kpi   = round(self.collaboration * 10, 1)
        punctuality_kpi     = round(self.punctuality * 10, 1)
        safety_kpi          = round(self.safety_compliance * 10, 1)
        productivity_kpi    = round(self.overall_score * 10, 1)

        kpi, created = KPI.objects.get_or_create(
            employee=self.employee,
            period=self.period,
            defaults={
                'productivity':       productivity_kpi,
                'efficiency':         efficiency_kpi,
                'quality_of_work':    quality_kpi,
                'team_collaboration': collaboration_kpi,
                'attendance_rate':    punctuality_kpi,
                'safety_compliance':  safety_kpi,
            }
        )

        if not created:
            kpi.productivity       = productivity_kpi
            kpi.efficiency         = efficiency_kpi
            kpi.quality_of_work    = quality_kpi
            kpi.team_collaboration = collaboration_kpi
            kpi.attendance_rate    = punctuality_kpi
            kpi.safety_compliance  = safety_kpi
            kpi.save()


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