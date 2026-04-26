from django.urls import path
from . import views

app_name = 'resumes'

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('upload/', views.upload_resume, name='upload'),
    path('<int:pk>/', views.resume_detail, name='detail'),
    path('history/', views.resume_history, name='history'),
    path('<int:pk>/delete/', views.delete_resume, name='delete'),
]
