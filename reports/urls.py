from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard_view, name='dashboard'),
    path('report/', views.report_view, name='report'),
    path('report/<int:report_id>/', views.report_detail_view, name='report_detail'),
    path('verify/<int:report_id>/', views.verify_report, name='verify_report'),
]