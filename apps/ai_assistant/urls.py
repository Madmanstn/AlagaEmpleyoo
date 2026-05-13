from django.urls import path
from . import views

app_name = 'ai_assistant'

urlpatterns = [
    path('', views.ai_dashboard, name='dashboard'),
    path('assign/<int:project_id>/', views.run_ai_assignment, name='run_assignment'),
    path('accept/<int:log_id>/', views.accept_recommendation, name='accept'),
    path('reject/<int:log_id>/', views.reject_recommendation, name='reject'),
    path('analyze/<int:worker_id>/', views.analyze_worker, name='analyze_worker'),
    path('generate-insights/', views.generate_all_insights, name='generate_insights'),
    path('stream-insights/', views.stream_insights, name='stream_insights'),
]