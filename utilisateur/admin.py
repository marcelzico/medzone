from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User
from .forms import UserRegisterForm

class CustomUserAdmin(UserAdmin):
    add_form = UserRegisterForm
    model = User
    
    list_display = (
        'username',
        'email',
        'first_name',
        'last_name',
        'is_student',
        'is_teacher',
        'is_staff'
    )
    list_filter = ('is_student', 'is_teacher', 'is_staff', 'is_superuser')
    
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal Info', {
            'fields': (
                'first_name',
                'last_name',
                'email',
                'profile_pic',
                'bio'
            )
        }),
        ('Education', {
            'fields': (
                'level_of_study',
                'institution',
                'IM'
            )
        }),
        ('Contact Info', {
            'fields': (
                'phone_number',
                'address',
                'city',
                'country'
            )
        }),
        ('Social Media', {
            'fields': (
                'twitter',
                'facebook',
                'linkedin',
                'instagram'
            )
        }),
        ('Permissions', {
            'fields': (
                'is_active',
                'is_staff',
                'is_superuser',
                'is_student',
                'is_teacher',
                'groups',
                'user_permissions'
            )
        }),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'username',
                'email',
                'first_name',
                'last_name',
                'profile_type',
                'password1',
                'password2'
            ),
        }),
    )
    
    search_fields = ('username', 'email', 'first_name', 'last_name')
    ordering = ('username',)

admin.site.register(User, CustomUserAdmin)