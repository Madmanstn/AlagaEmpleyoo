from django.db import models
from apps.accounts.models import User


class Department(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    head = models.ForeignKey(
        User,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='headed_departments'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']


class Skill(models.Model):
    name = models.CharField(max_length=100)
    category = models.CharField(max_length=50, blank=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']


class EmployeeProfile(models.Model):

    TRADE_CHOICES = [
        ('mason', 'Mason'),
        ('carpenter', 'Carpenter'),
        ('electrician', 'Electrician'),
        ('welder', 'Welder'),
        ('laborer', 'General Laborer'),
        ('plumber', 'Plumber'),
        ('steel_worker', 'Steel Worker'),
        ('foreman', 'Foreman'),
        ('painter', 'Painter'),
        ('tile_setter', 'Tile Setter'),
        ('other', 'Other'),
    ]

    EMPLOYMENT_STATUS = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('on_leave', 'On Leave'),
        ('terminated', 'Terminated'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile'
    )
    department = models.ForeignKey(
        Department,
        null=True,
        blank=True,
        on_delete=models.SET_NULL
    )
    skills = models.ManyToManyField(Skill, blank=True)
    trade = models.CharField(
        max_length=50,
        choices=TRADE_CHOICES,
        default='laborer'
    )
    license_number = models.CharField(
        max_length=100,
        blank=True
    )
    years_of_experience = models.IntegerField(default=0)
    employee_id = models.CharField(max_length=20, unique=True)
    date_hired = models.DateField()
    employment_status = models.CharField(
        max_length=20,
        choices=EMPLOYMENT_STATUS,
        default='active'
    )
    position = models.CharField(max_length=100, blank=True)
    daily_rate = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=0.00
    )
    is_available = models.BooleanField(default=True)
    current_workload_hours = models.FloatField(default=0.0)
    phone_number = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    emergency_contact_name = models.CharField(
        max_length=100,
        blank=True
    )
    emergency_contact_number = models.CharField(
        max_length=20,
        blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.get_trade_display()}"

    def get_attendance_rate(self):
        try:
            from apps.attendance.models import AttendanceRecord
            total = AttendanceRecord.objects.filter(
                employee=self.user
            ).count()
            if total == 0:
                return 0
            present = AttendanceRecord.objects.filter(  
                employee=self.user,
                status__in=['present', 'late']
            ).count()
            return round((present / total) * 100, 1)
        except Exception:
            return 0

    def get_performance_score(self):
        try:
            from apps.performance.models import SupervisorRating
            ratings = SupervisorRating.objects.filter(
                employee=self.user
            )
            if not ratings.exists():
                return 0
            total = sum(r.overall_score for r in ratings)
            return round(total / ratings.count(), 1)
        except Exception:
            return 0

    def get_performance_score_percent(self):
        score = self.get_performance_score()
        return round(score * 10, 1)

    class Meta:
        ordering = ['user__last_name']