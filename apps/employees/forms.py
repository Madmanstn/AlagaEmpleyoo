from django import forms
from apps.accounts.models import User
from .models import EmployeeProfile, Department, Skill


class EmployeeCreateForm(forms.ModelForm):
    # User fields
    first_name = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    last_name = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    username = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    email = forms.EmailField(
        required=False,
        widget=forms.EmailInput(attrs={'class': 'form-control'})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control'})
    )

    class Meta:
        model = EmployeeProfile
        fields = [
            'employee_id',
            'department',
            'trade',
            'position',
            'date_hired',
            'daily_rate',
            'years_of_experience',
            'license_number',
            'phone_number',
            'address',
            'emergency_contact_name',
            'emergency_contact_number',
            'skills',
        ]
        widgets = {
            'employee_id': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. EMP-001'
            }),
            'department': forms.Select(attrs={
                'class': 'form-control'
            }),
            'trade': forms.Select(attrs={
                'class': 'form-control'
            }),
            'position': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. Lead Mason'
            }),
            'date_hired': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'daily_rate': forms.NumberInput(attrs={
                'class': 'form-control'
            }),
            'years_of_experience': forms.NumberInput(attrs={
                'class': 'form-control'
            }),
            'license_number': forms.TextInput(attrs={
                'class': 'form-control'
            }),
            'phone_number': forms.TextInput(attrs={
                'class': 'form-control'
            }),
            'address': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2
            }),
            'emergency_contact_name': forms.TextInput(attrs={
                'class': 'form-control'
            }),
            'emergency_contact_number': forms.TextInput(attrs={
                'class': 'form-control'
            }),
            'skills': forms.CheckboxSelectMultiple(),
        }


class EmployeeUpdateForm(forms.ModelForm):
    class Meta:
        model = EmployeeProfile
        fields = [
            'department',
            'trade',
            'position',
            'date_hired',
            'daily_rate',
            'employment_status',
            'years_of_experience',
            'license_number',
            'phone_number',
            'address',
            'emergency_contact_name',
            'emergency_contact_number',
            'skills',
            'is_available',
        ]
        widgets = {
            'department': forms.Select(attrs={
                'class': 'form-control'
            }),
            'trade': forms.Select(attrs={
                'class': 'form-control'
            }),
            'position': forms.TextInput(attrs={
                'class': 'form-control'
            }),
            'date_hired': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'daily_rate': forms.NumberInput(attrs={
                'class': 'form-control'
            }),
            'employment_status': forms.Select(attrs={
                'class': 'form-control'
            }),
            'years_of_experience': forms.NumberInput(attrs={
                'class': 'form-control'
            }),
            'license_number': forms.TextInput(attrs={
                'class': 'form-control'
            }),
            'phone_number': forms.TextInput(attrs={
                'class': 'form-control'
            }),
            'address': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2
            }),
            'emergency_contact_name': forms.TextInput(attrs={
                'class': 'form-control'
            }),
            'emergency_contact_number': forms.TextInput(attrs={
                'class': 'form-control'
            }),
            'skills': forms.CheckboxSelectMultiple(),
            'is_available': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }