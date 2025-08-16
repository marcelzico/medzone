from django.urls import path
from django.contrib.auth.views import LoginView, LogoutView
# from . import views
from .views import SimpleLoginView, custom_logout, profile, dashboard, premier_page, profile_update, register # SignUpView, custom_login,

app_name = 'utilisateur'

urlpatterns = [
    path('', premier_page, name='premier-page'),
    path('register/', register, name='register'),
    path('logout/', custom_logout, name='logout'),
    path('profile/', profile, name='profile'),
    path('dashboard/', dashboard, name = "dashboard"),
    path('update-profile/', profile_update, name="profile_update"),
    path('login/', SimpleLoginView.as_view(), name='login'),

]