from django.shortcuts import redirect
from django.contrib import messages


class RoleBasedAccessMiddleware:
    """
    Middleware to enforce role-based access.
    Blocks workers from accessing HR-only pages.
    """

    # Pages workers cannot access
    WORKER_BLOCKED_PATHS = [
        '/employees/',
        '/attendance/time-in/',
        '/attendance/report/',
        '/performance/',
        '/projects/',
        '/ai/',
        '/accounts/register/',
        '/accounts/users/',
    ]

    # Pages only accessible when not logged in
    PUBLIC_PATHS = [    
        '/accounts/login/',
        '/accounts/logout/',
        '/admin/',
    ]

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            if request.user.role == 'worker':
                path = request.path
                for blocked in self.WORKER_BLOCKED_PATHS:
                    if path.startswith(blocked):
                        messages.error(
                            request,
                            'Access denied. '
                            'This page is for HR staff only.'
                        )
                        return redirect('/dashboard/')

        response = self.get_response(request)
        return response