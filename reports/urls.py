from django.urls import path
from . import views

app_name = 'reports'

urlpatterns = [
    path('<int:report_id>/result/', views.report_detail, name='result'),
    path('', views.report_list, name='list'),
    path('<int:pk>/star/', views.toggle_star, name='toggle_star'),
    path('<int:pk>/download/', views.download_report, name='download'),
]
