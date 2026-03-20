from django.urls import path
from . import views

app_name = 'performance'

urlpatterns = [
    path('', views.performance_list, name='list'),
    path('<int:pk>/', views.performance_detail, name='detail'),
    path('<int:pk>/rate/', views.rate_worker, name='rate'),
    path('<int:pk>/kpi/add/', views.kpi_create, name='kpi_create'),
]