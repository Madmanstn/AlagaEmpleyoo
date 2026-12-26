from django.contrib import admin
from django.urls import path, include, re_path
from django.conf import settings
from django.shortcuts import redirect
from django.views.static import serve

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', lambda request: redirect('/accounts/login/')),
    path('accounts/', include('apps.accounts.urls')),
    path('dashboard/', include('apps.analytics.urls')),
    path('employees/', include('apps.employees.urls')),
    path('attendance/', include('apps.attendance.urls')),
    path('performance/', include('apps.performance.urls')),
    path('projects/', include('apps.projects.urls')),
    path('ai/', include('apps.ai_assistant.urls')),
    path('notifications/', include('apps.notifications.urls')),
    path('my-profile/', include('apps.workers.urls')),

    # Uploaded avatars, served in production too (django's static() helper only
    # works with DEBUG on). Render's free disk is temporary, so uploads last
    # until the app sleeps or redeploys; move to cloud storage to keep them.
    re_path(r'^media/(?P<path>.*)$', serve, {'document_root': settings.MEDIA_ROOT}),
]