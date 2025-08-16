from django import forms
from .models import Unite, Chapter, EnrollmentRequest
from utilisateur.models import User
    

class SubjectForm(forms.ModelForm):
    class Meta:
        model = Unite
        fields = ['title', 'semester']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'semester': forms.Select(attrs={"class": 'form-select'}),
        }

class ChapterForm(forms.ModelForm):
    class Meta:
        model = Chapter
        fields = ['title', 'prof', 'order', 'is_active']
        widgets = {
            'title': forms.TextInput(attrs={"class": "form-control"}),
            'order': forms.NumberInput(attrs={'min': 1, "class": "form-control"}),
            'prof': forms.TextInput(attrs={"class": "form-control"}),
            'is_active': forms.CheckboxInput(attrs={"class": "form-check"}),
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)
        # if self.instance and self.instance.pk:
        #     self.fields['prof'].initial = self.instance.prof



class EnrollmentRequestForm(forms.ModelForm):
    unite = forms.ModelMultipleChoiceField(
        queryset=Unite.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        required=True
    )
    
    class Meta:
        model = EnrollmentRequest
        fields = ['unite']
        
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
    
    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.student = self.user
        if commit:
            instance.save()
            self.save_m2m()
        return instance