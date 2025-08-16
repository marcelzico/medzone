from django.urls import path
from utilisateur import views
app_name = 'dashboard'
urlpatterns = [
    path('', views.dashboard, name='dashboard'),
]