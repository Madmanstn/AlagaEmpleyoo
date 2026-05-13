from django.urls import path
from . import views

app_name = 'attendance'

urlpatterns = [
    path('', views.attendance_view, name='attendance'),
    path('time-in/', views.time_in_view, name='time_in'),
    path('time-out/<int:record_id>/', views.time_out_view, name='time_out'),
    path('report/', views.attendance_report_view, name='report'),
    path('mark-absent/<int:worker_id>/', views.mark_absent, name='mark_absent'),
    path('mark-absent-all/', views.mark_absent_all, name='mark_absent_all'),

    # ─── Leave Request URLs ───────────────────────
    path('leave/', views.leave_request_create, name='leave_request'),
    path('my-leaves/', views.my_leave_requests, name='my_leaves'),
    path('my-leaves/<int:pk>/', views.leave_detail, name='leave_detail'),
    path('leaves/', views.leave_list, name='leave_list'),
    path('leaves/<int:pk>/review/', views.leave_review, name='leave_review'),
]