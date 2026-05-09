from django.urls import path
from . import views

app_name = 'workers'

urlpatterns = [
    path('', views.my_profile, name='my_profile'),
    path('attendance/', views.my_attendance, name='my_attendance'),
    path('performance/', views.my_performance, name='my_performance'),
    path('assignment/', views.my_assignment, name='my_assignment'),
    path('tasks/', views.my_tasks, name='my_tasks'),
    path('tasks/<int:task_id>/complete/', views.complete_task, name='complete_task'),
    path('skills/', views.my_skills, name='my_skills'),
]