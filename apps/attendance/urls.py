from django.urls import path
from . import views

app_name = 'attendance'

urlpatterns = [
    path('', views.attendance_view, name='attendance'),
    path('time-in/', views.time_in_view, name='time_in'),
    path('time-out/<int:record_id>/', views.time_out_view, name='time_out'),
    path('report/', views.attendance_report_view, name='report'),
]