from django.urls import path
from . import views

app_name = 'projects'

urlpatterns = [
    path('', views.project_list, name='list'),
    path('add/', views.project_create, name='create'),
    path('<int:pk>/', views.project_detail, name='detail'),
    path('<int:pk>/edit/', views.project_edit, name='edit'),
    path('<int:pk>/assign/', views.project_assign, name='assign'),
    path('<int:pk>/unassign/<int:assignment_id>/', views.project_unassign, name='unassign'),
    path('<int:pk>/tasks/add/', views.task_create, name='task_create'),
    path('<int:pk>/tasks/<int:task_id>/complete/', views.task_complete, name='task_complete'),
]