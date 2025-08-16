from django.contrib import admin
from django import forms
from .models import Unite, Chapter, EnrollmentRequest
from lessoncopy.models import Copy
from utilisateur.models import User
from django.utils import timezone


# Register your models here.
class CopyInline (admin.TabularInline):
    model = Copy

class ChapterAdmin (admin.ModelAdmin):
    inlines = [CopyInline]

class ChapterInline (admin.TabularInline):
    model = Chapter

@admin.register(EnrollmentRequest)
class EnrollmentRequestAdmin(admin.ModelAdmin):
    # list_display = ('student', 'unite', 'status', 'requested_at')
    # list_filter = ('status', 'unite')
    actions = ['approve_requests', 'reject_requests']
    ordering = ['status', 'requested_at']
    
    def approve_requests(self, request, queryset):
        queryset.update(
            status=EnrollmentRequest.APPROVED,
            processed_at=timezone.now(),
            processed_by=request.user
        )
        # Create actual enrollments here
        self.message_user(request, "Selected requests approved")
    
    def reject_requests(self, request, queryset):
        queryset.update(
            status=EnrollmentRequest.REJECTED,
            processed_at=timezone.now(),
            processed_by=request.user
        )
        
        self.message_user(request, "Selected requests rejected")

class UniteAdminForm(forms.ModelForm):
    students = forms.ModelMultipleChoiceField(
        queryset=User.objects.filter(groups__name='Students'),
        required=False
    )
    
    class Meta:
        model = Unite
        fields = '__all__'

@admin.register(Unite)
class UniteAdmin(admin.ModelAdmin):
    inlines= [ChapterInline]
    form = UniteAdminForm
    
    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)
        # Create enrollments for selected students
        form.instance.students.set(form.cleaned_data['students'])

admin.site.register (Chapter, ChapterAdmin)