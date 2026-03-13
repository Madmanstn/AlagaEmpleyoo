from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import LoginForm, RegisterUserForm, ChangePasswordForm, ProfileUpdateForm
from .models import User

# ─── LOGIN ────────────────────────────────────────────
def login_view(request):
    if request.user.is_authenticated:
        return redirect('/dashboard/')

    form = LoginForm(request, data=request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.get_full_name()}!')
            return redirect('/dashboard/')
        else:
            messages.error(request, 'Invalid username or password.')

    return render(request, 'accounts/login.html', {'form': form})

# ─── LOGOUT ───────────────────────────────────────────
@login_required
def logout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('/accounts/login/')

# ─── REGISTER (HR Manager only) ───────────────────────
@login_required
def register_view(request):
    if not request.user.is_hr():
        messages.error(request, 'You do not have permission to create accounts.')
        return redirect('/dashboard/')

    form = RegisterUserForm(request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            form.save()
            messages.success(request, 'User account created successfully.')
            return redirect('/accounts/users/')
        else:
            messages.error(request, 'Please correct the errors below.')

    return render(request, 'accounts/register.html', {'form': form})

# ─── PROFILE ──────────────────────────────────────────
@login_required
def profile_view(request):
    form = ProfileUpdateForm(
        request.POST or None,
        request.FILES or None,
        instance=request.user
    )
    if request.method == 'POST':
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully.')
            return redirect('/accounts/profile/')

    return render(request, 'accounts/profile.html', {'form': form})

# ─── CHANGE PASSWORD ──────────────────────────────────
@login_required
def change_password_view(request):
    form = ChangePasswordForm(request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            user = request.user
            old_password = form.cleaned_data['old_password']
            new_password = form.cleaned_data['new_password']

            if user.check_password(old_password):
                user.set_password(new_password)
                user.save()
                update_session_auth_hash(request, user)
                messages.success(request, 'Password changed successfully.')
                return redirect('/accounts/profile/')
            else:
                messages.error(request, 'Old password is incorrect.')

    return render(request, 'accounts/change_password.html', {'form': form})

# ─── USER LIST (HR Manager only) ──────────────────────
@login_required
def user_list_view(request):
    if not request.user.is_hr():
        return redirect('/dashboard/')

    users = User.objects.all().order_by('role', 'last_name')
    return render(request, 'accounts/user_list.html', {'users': users})