from django.shortcuts import redirect
from django.contrib import messages
from functools import wraps


def hr_required(view_func):
    """Only HR Manager and Admin can access."""     
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('/accounts/login/')
        if request.user.role not in ['admin', 'hr_manager']:
            messages.error(
                request,
                'Access denied. HR Manager access required.'
            )
            return redirect('/dashboard/')
        return view_func(request, *args, **kwargs)
    return wrapper


def supervisor_required(view_func):
    """HR Manager, Admin and Supervisor can access."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('/accounts/login/')
        if request.user.role not in ['admin', 'hr_manager', 'supervisor']:
            messages.error(
                request,
                'Access denied. Supervisor access required.'
            )
            return redirect('/dashboard/')
        return view_func(request, *args, **kwargs)
    return wrapper


def worker_required(view_func):
    """Only Workers can access."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('/accounts/login/')
        if request.user.role != 'worker':
            messages.error(
                request,
                'Access denied.'
            )
            return redirect('/dashboard/')
        return view_func(request, *args, **kwargs)
    return wrapper


def not_worker(view_func):
    """Block workers from accessing HR pages."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('/accounts/login/')
        if request.user.role == 'worker':
            messages.error(
                request,
                'Access denied. This page is for HR staff only.'
            )
            return redirect('/dashboard/')
        return view_func(request, *args, **kwargs)
    return wrapper