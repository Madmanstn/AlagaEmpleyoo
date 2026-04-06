from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import redirect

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
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)