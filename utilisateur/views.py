
from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.generic import CreateView
from django.urls import reverse_lazy 
from .forms import UserRegisterForm, UserCreationForm, LoginForm, UserUpdateForm, ProfileUpdateForm, UserRegisterForm, UserProfileForm
from django.contrib.auth.views import LoginView
from lecon.models import Unite, Chapter, EnrollmentRequest


def premier_page (request):
    return render (request, "utilisateur/premier-page.html")

@login_required
def custom_logout(request):
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('utilisateur:login')

@login_required
def profile(request):
    if request.method == 'POST':
        u_form = UserUpdateForm(request.POST, instance=request.user)
        p_form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user)
        
        if u_form.is_valid() and p_form.is_valid():
            u_form.save()
            p_form.save()
            messages.success(request, f'Your account has been updated!')
            return redirect('utilisateur:profile')
    else:
        u_form = UserUpdateForm(instance=request.user)
        p_form = ProfileUpdateForm(instance=request.user)
    
    context = {
        'u_form': u_form,
        'p_form': p_form
    }
    return render(request, 'utilisateur/profile.html', context)

@login_required
def dashboard(request):
    if request.user.is_teacher:
        return render(request, 'dashboard/teacher.html')
    
    elif (request.user.is_superuser or request.user.is_staff) and (request.user.is_teacher or request.user.is_student):
        enrolled_subjects = Unite.objects.all()
        return render (request, 'dashboard/administration.html', {
        'enrolled_subjects': enrolled_subjects
    })
    else:
        enrolled_subjects = EnrollmentRequest.objects.filter(student=request.user, status=EnrollmentRequest.APPROVED)
        return render(request, 'dashboard/student.html', {
        'enrolled_subjects': enrolled_subjects
    })


def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('utilisateur:profile_update')
    else:
        form = UserRegisterForm()
    return render(request, 'utilisateur/register.html', {'form': form})

def profile_update(request):
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect('utilisateur:dashboard')
    else:
        form = UserProfileForm(instance=request.user)
    return render(request, 'utilisateur/profile_update.html', {'form': form})

class SimpleLoginView(LoginView):
    form_class = LoginForm
    template_name = 'utilisateur/login.html'

