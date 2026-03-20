from django import forms
from .models import KPI, SupervisorRating, PerformanceGoal
from apps.accounts.models import User


class KPIForm(forms.ModelForm):
    class Meta:
        model = KPI
        fields = ['employee', 'period', 'tasks_completed', 'tasks_total', 'notes']
        widgets = {
            'employee': forms.Select(attrs={'class': 'form-control'}),
            'period': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. 2025-Q1'
            }),
            'tasks_completed': forms.NumberInput(attrs={'class': 'form-control'}),
            'tasks_total': forms.NumberInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['employee'].queryset = User.objects.filter(
            role='worker'
        ).order_by('last_name')


class SupervisorRatingForm(forms.ModelForm):
    class Meta:
        model = SupervisorRating
        fields = [
            'period',
            'efficiency',
            'quality',
            'collaboration',
            'punctuality',
            'safety_compliance',
            'comments',
        ]
        widgets = {
            'period': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. 2025-Q1'
            }),
            'efficiency': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1, 'max': 10
            }),
            'quality': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1, 'max': 10
            }),
            'collaboration': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1, 'max': 10
            }),
            'punctuality': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1, 'max': 10
            }),
            'safety_compliance': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1, 'max': 10
            }),
            'comments': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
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
            'description': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 3
            }),
            'target_date': forms.DateInput(attrs={
                'class': 'form-control', 'type': 'date'
            }),
            'status': forms.Select(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['employee'].queryset = User.objects.filter(
            role='worker'
        ).order_by('last_name')