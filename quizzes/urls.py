from django.urls import path
from . import views

app_name = 'quizzes'

urlpatterns = [
    # RESULTS
    path('mcq-quiz-results/', views.mcq_quiz_results, name='mcq_quiz_results'),
    path('qa-quiz-results/', views.qa_quiz_results, name='qa_quiz_results'),
    path('mcq-results/', views.mcq_results, name='mcq_results'),
    path('qa-results/', views.qa_results, name='qa_results'),
    path('tf-results/', views.tf_results, name='tf_results'),

    # MCQ related
    path('mcq/upload-csv/<int:chapter_id>/', views.upload_csv_mcq, name='upload_csv_mcq'),
    path('mcq/create/<int:chapter_pk>/', views.create_mcq, name='create_mcq'),
    path('mcq/<int:chapter_id>/start', views.start_mcq, name='start_mcq'),
    path('mcq/<int:chapter_id>/submit', views.submit_mcq, name='submit_mcq'),
    
    # MCQ Quiz related
    path('mcq-quiz/create/<int:subject_pk>/', views.create_mcq_quiz, name='create_mcq_quiz'),
    path('mcq-quiz/<int:quiz_id>/', views.start_mcq_quiz, name='start_mcq_quiz'),
    path('mcq-attempt/<int:attempt_id>/submit/', views.submit_mcq_quiz, name='submit_mcq_quiz'),
    
    # QA related 
    path('qa/upload-csv/<int:chapter_id>/', views.upload_csv_qa, name='upload_csv_qa'),
    path('qa/create/<int:chapter_pk>/', views.create_qa, name='create_qa'),
    path('qa/<int:chapter_id>/start_qa/', views.start_qa, name="start_qa"),
    path('qa/<int:chapter_id>/submit_qa/', views.submit_qa, name="submit_qa"),

    # QA Quiz related
    path('qa-quiz/create/<int:subject_pk>/', views.create_qa_quiz, name='create_qa_quiz'),
    path('qa-quiz/<int:quiz_id>/', views.start_qa_quiz, name='start_qa_quiz'),
    path('qa-attempt/<int:attempt_id>/submit/', views.submit_qa_quiz, name='submit_qa_quiz'),

    # True or false
    path('tf/upload-csv/<int:chapter_id>/', views.upload_csv_tf, name='upload_csv_tf'),
    path('tf/<int:chapter_id>/start-tf/', views.start_tf, name='start_tf'),
]
