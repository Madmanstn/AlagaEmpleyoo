from django import forms
from .models import KPI, SupervisorRating, PerformanceGoal
from apps.accounts.models import User


class KPIForm(forms.ModelForm):
    class Meta:
        model = KPI
        fields = [
            'period',
            'productivity', 'efficiency', 'attendance_rate',
            'quality_of_work', 'team_collaboration', 'safety_compliance',
            'notes',
        ]
        widgets = {
            'period': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'e.g. 2026-Q1'
            }),
            'productivity': forms.NumberInput(attrs={
                'class': 'form-control', 'min': 0, 'max': 100, 'step': 0.1,
                'placeholder': '0 – 100'
            }),
            'efficiency': forms.NumberInput(attrs={
                'class': 'form-control', 'min': 0, 'max': 100, 'step': 0.1,
                'placeholder': '0 – 100'
            }),
            'attendance_rate': forms.NumberInput(attrs={
                'class': 'form-control', 'min': 0, 'max': 100, 'step': 0.1,
                'placeholder': 'Leave 0 to auto-fill from attendance'
            }),
            'quality_of_work': forms.NumberInput(attrs={
                'class': 'form-control', 'min': 0, 'max': 100, 'step': 0.1,
                'placeholder': '0 – 100'
            }),
            'team_collaboration': forms.NumberInput(attrs={
                'class': 'form-control', 'min': 0, 'max': 100, 'step': 0.1,
                'placeholder': '0 – 100'
            }),
            'safety_compliance': forms.NumberInput(attrs={
                'class': 'form-control', 'min': 0, 'max': 100, 'step': 0.1,
                'placeholder': '0 – 100'
            }),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['attendance_rate'].required = False


class SupervisorRatingForm(forms.ModelForm):
    class Meta:
        model = SupervisorRating
        fields = [
            'period', 'efficiency', 'quality',
            'collaboration', 'punctuality', 'safety_compliance', 'comments',
        ]
        widgets = {
            'period': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'e.g. 2026-Q1'
            }),
            'efficiency': forms.NumberInput(attrs={
                'class': 'form-control', 'min': 1, 'max': 10
            }),
            'quality': forms.NumberInput(attrs={
                'class': 'form-control', 'min': 1, 'max': 10
            }),
            'collaboration': forms.NumberInput(attrs={
                'class': 'form-control', 'min': 1, 'max': 10
            }),
            'punctuality': forms.NumberInput(attrs={
                'class': 'form-control', 'min': 1, 'max': 10
            }),
            'safety_compliance': forms.NumberInput(attrs={
                'class': 'form-control', 'min': 1, 'max': 10
            }),
            'comments': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 3,
                'placeholder': 'Additional comments...'
            }),
        }


class PerformanceGoalForm(forms.ModelForm):
    class Meta:
        model = PerformanceGoal
        fields = ['employee', 'title', 'description', 'target_date', 'status']
        widgets = {
            'employee': forms.Select(attrs={'class': 'form-control'}),
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'target_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['employee'].queryset = User.objects.filter(
            role='worker'
        ).order_by('last_name')