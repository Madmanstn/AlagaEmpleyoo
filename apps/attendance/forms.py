from django import forms
from .models import AttendanceRecord


class TimeInForm(forms.ModelForm):
    class Meta:
        model = AttendanceRecord
        fields = ['employee', 'notes']
        widgets = {
            'employee': forms.Select(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2,
                'placeholder': 'Optional notes...'
            }),
        }


class TimeOutForm(forms.Form):
    notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 2,
            'placeholder': 'Optional notes...'
        })
    )


class AttendanceReportForm(forms.Form):
    date_from = forms.DateField(
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
    date_to = forms.DateField(
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
    employee = forms.ChoiceField(
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    status = forms.ChoiceField(
        required=False,
        choices=[('', 'All')] + AttendanceRecord.STATUS_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from apps.accounts.models import User
        employees = User.objects.filter(role='worker').order_by('last_name')
        self.fields['employee'].choices = [('', 'All Workers')] + [
            (e.id, e.get_full_name()) for e in employees
        ]