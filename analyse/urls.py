from django.urls import path
from . import views

app_name = 'analyse'

urlpatterns = [
    path('', views.study_analytics, name='study_analytics'),
    path('performance/', views.performance_analytics, name='performance_analytics'),
]