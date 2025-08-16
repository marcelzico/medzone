from django.urls import path
from . import views

app_name = 'lecon'

urlpatterns = [
    path('', views.subject_list, name='subject_list'),
    path('create/', views.create_subject, name='create_subject'),
    path('<int:pk>/', views.subject_detail, name='subject_detail'),
    path('<int:unite_id>/chapters/create/', views.create_chapter, name='create_chapter'),
    path('<int:subject_pk>/chapters/<int:chapter_pk>/', views.chapter_detail, name='chapter_detail'),
    path("enrollment-request/", views.enrollment_request, name = "enrollment_request"),
]