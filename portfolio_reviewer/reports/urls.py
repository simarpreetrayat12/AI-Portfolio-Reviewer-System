from django.urls import path
from . import views

urlpatterns = [
    path('<int:report_id>/', views.view_report, name='view_report'),
    path('list/', views.report_list, name='report_list'),
    path('<int:report_id>/bookmark/', views.toggle_bookmark, name='toggle_bookmark'),
    path('<int:report_id>/download/', views.download_report, name='download_report'),
    path('<int:report_id>/delete/', views.delete_report, name='delete_report'),
    path('stats/skills/', views.get_skill_stats, name='skill_stats'),
]
