from django.db import models
from apps.accounts.models import User
from apps.employees.models import Skill


class Project(models.Model):

    STATUS_CHOICES = [
        ('planning', 'Planning'),
        ('active', 'Active'),
        ('on_hold', 'On Hold'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    PHASE_CHOICES = [
        ('site_prep', 'Site Preparation'),
        ('foundation', 'Foundation'),
        ('framing', 'Framing'),
        ('roofing', 'Roofing'),
        ('electrical', 'Electrical'),
        ('plumbing', 'Plumbing'),
        ('finishing', 'Finishing'),
        ('inspection', 'Inspection'),
    ]

    PRIORITY_CHOICES = [
        (1, 'Low'),
        (2, 'Normal'),
        (3, 'High'),
        (4, 'Urgent'),
    ]

    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    location = models.CharField(max_length=200, blank=True)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='planning'
    )
    phase = models.CharField(
        max_length=20,
        choices=PHASE_CHOICES,
        default='site_prep'
    )
    priority = models.IntegerField(
        choices=PRIORITY_CHOICES,
        default=2
    )
    required_skills = models.ManyToManyField(
        Skill,
        blank=True
    )
    site_manager = models.ForeignKey(
        User,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='managed_projects'
    )
    worker_capacity = models.IntegerField(
        default=0,
        help_text='Maximum number of workers on this site'
    )
    start_date = models.DateField(null=True, blank=True)
    deadline = models.DateField(null=True, blank=True)
    created_by = models.ForeignKey(
        User,
        null=True,
        on_delete=models.SET_NULL,
        related_name='projects_created'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.name

    def get_worker_count(self):
        return self.assignments.filter(
            is_active=True
        ).count()

    def is_full(self):
        if self.worker_capacity == 0:
            return False
        return self.get_worker_count() >= self.worker_capacity


# ─── PROJECT ASSIGNMENT ───────────────────────────────
class ProjectAssignment(models.Model):
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name='assignments'
    )
    employee = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='project_assignments'
    )
    role = models.CharField(max_length=100, blank=True)
    assigned_by = models.ForeignKey(
        User,
        null=True,
        on_delete=models.SET_NULL,
        related_name='assignments_made'
    )
    assigned_date = models.DateField(auto_now_add=True)
    estimated_hours = models.FloatField(default=0)
    is_active = models.BooleanField(default=True)

    # AI Assignment fields
    ai_match_score = models.FloatField(
        default=0,
        help_text='0 if manual, >0 if AI assigned'
    )
    ai_rationale = models.TextField(blank=True)
    is_ai_assigned = models.BooleanField(default=False)

    class Meta:
        ordering = ['-assigned_date']
        unique_together = ['project', 'employee']

    def __str__(self):
        return f"{self.employee.get_full_name()} → {self.project.name}"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Update employee availability
        self._update_employee_availability()

    def _update_employee_availability(self):
        try:
            profile = self.employee.profile
            active_assignments = ProjectAssignment.objects.filter(
                employee=self.employee,
                is_active=True
            ).count()
            profile.is_available = active_assignments == 0
            total_hours = ProjectAssignment.objects.filter(
                employee=self.employee,
                is_active=True
            ).aggregate(
                total=models.Sum('estimated_hours')
            )['total'] or 0
            profile.current_workload_hours = total_hours
            profile.save()
        except Exception:
            pass


# ─── TASK ─────────────────────────────────────────────
class Task(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name='tasks'
    )
    assigned_to = models.ForeignKey(
        User,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='tasks'
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    due_date = models.DateField(null=True, blank=True)
    estimated_hours = models.FloatField(default=0)
    actual_hours = models.FloatField(null=True, blank=True)
    is_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} — {self.project.name}"


# ─── WORKLOAD SNAPSHOT ────────────────────────────────
class WorkloadSnapshot(models.Model):
    employee = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='workload_snapshots'
    )
    date = models.DateField(auto_now_add=True)
    active_tasks = models.IntegerField(default=0)
    active_projects = models.IntegerField(default=0)
    total_hours_assigned = models.FloatField(default=0)
    overload_threshold = models.FloatField(default=40.0)
    is_overloaded = models.BooleanField(default=False)

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return f"{self.employee.get_full_name()} - {self.date}"