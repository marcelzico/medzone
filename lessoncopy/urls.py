from django.urls import path
from .views import copy_create, CopyUpdateView, upload_document, copy_view, modify_copy,delete_copy
app_name = 'lessoncopy'
urlpatterns = [
    path('chapter/<int:chapter_id>/copy/create/', copy_create, name='copy_create'),
    path('copy/<int:pk>/edit/', CopyUpdateView.as_view(), name='copy_edit'),
    path('chapter/<int:chapter_id>/upload/', upload_document, name="chapter-upload-document"),
    path('<int:unite_id>/chapters/<int:chapter_id>/lesson/', copy_view, name='lesson'),
    path('chapters/<int:chapter_id>/modify/<int:copy_id>/', modify_copy, name='modify'),
    path('chapters/<int:chapter_id>/delete/<int:copy_id>/', delete_copy, name='delete'),
]
