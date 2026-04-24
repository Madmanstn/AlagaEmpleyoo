from django import forms
from .models import Project, ProjectAssignment, Task
from apps.accounts.models import User
from apps.employees.models import Skill


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = [
            'name', 'description', 'location',
            'status', 'phase', 'priority',
            'required_skills', 'site_manager',
            'worker_capacity', 'start_date', 'deadline',
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 3
            }),
            'location': forms.TextInput(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'phase': forms.Select(attrs={'class': 'form-control'}),
            'priority': forms.Select(attrs={'class': 'form-control'}),
            'required_skills': forms.CheckboxSelectMultiple(),
            'site_manager': forms.Select(attrs={'class': 'form-control'}),
            'worker_capacity': forms.NumberInput(attrs={'class': 'form-control'}),
            'start_date': forms.DateInput(attrs={
                'class': 'form-control', 'type': 'date'
            }),
            'deadline': forms.DateInput(attrs={
                'class': 'form-control', 'type': 'date'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['site_manager'].queryset = User.objects.filter(
            role__in=['supervisor', 'hr_manager', 'admin']
        ).order_by('last_name')
        self.fields['site_manager'].empty_label = '-- Select Manager --'


class ProjectAssignmentForm(forms.ModelForm):
    class Meta:
        model = ProjectAssignment
        fields = ['employee', 'role', 'estimated_hours']
        widgets = {
            'employee': forms.Select(attrs={'class': 'form-control'}),
            'role': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. Lead Mason, Electrician'
            }),
            'estimated_hours': forms.NumberInput(attrs={
                'class': 'form-control'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['employee'].queryset = User.objects.filter(
            role='worker'
        ).order_by('last_name')
        self.fields['employee'].empty_label = '-- Select Worker --'


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = [
            'title',
            'assigned_to',
            'due_date',
            'description',
            'estimated_hours',
            'status',
        ]
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter task title...',
            }),
            'assigned_to': forms.Select(attrs={
                'class': 'form-control',
            }),
            'due_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2,
            }),
            'estimated_hours': forms.NumberInput(attrs={
                'class': 'form-control',
            }),
            'status': forms.Select(attrs={
                'class': 'form-control',
            }),
        }

    def __init__(self, project=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if project:
            assigned_ids = project.assignments.filter(
                is_active=True
            ).values_list('employee_id', flat=True)

            self.fields['assigned_to'].queryset = User.objects.filter(
                id__in=assigned_ids
            )
        else:
            self.fields['assigned_to'].queryset = User.objects.filter(
                role='worker'
            )

        # ✅ Make these fields optional
        self.fields['assigned_to'].empty_label = '-- Select Worker --'
        self.fields['assigned_to'].required = False
        self.fields['due_date'].required = False
        self.fields['description'].required = False
        self.fields['estimated_hours'].required = False
        self.fields['status'].required = False