from django import forms
from .models import Copy, NIVEAU_CHOICES, Importer




class CopyForm(forms.ModelForm):
    class Meta:
        model = Copy
        fields = ['heading_level', 'heading','is_qe', 'content', 'explanation', 
                 'image', 'caption', 'table']
        widgets = {
            'heading': forms.TextInput(attrs={'class': 'form-control'}),
            'content': forms.Textarea(attrs={'rows': 5, 'class': 'richeditor form-control'}),
            'explanation': forms.Textarea(attrs={'rows': 5, 'class': 'form-control'}),
            'heading_level': forms.Select(choices=NIVEAU_CHOICES, attrs={'class': 'form-control-select'}),
            'caption': forms.Textarea(attrs={'class': 'form-control'}),
            'table': forms.Textarea(attrs={'class': 'form-control', 'rows': 8}),
        }

    def __init__(self, *args, **kwargs):
        self.chapter = kwargs.pop('chapter', None)
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        # Set initial heading level if not set
        # if not self.instance.pk and not self.initial.get('heading_level'):
        #     self.initial['heading_level'] = '3'  # Default heading level


class DocumentUploadForm(forms.ModelForm):
    class Meta:
        model = Importer
        fields = ['file']
        widgets = {
            # 'fie_type': forms.Select(attrs={'class': 'form-select'}),
            'file': forms.FileInput(attrs={'class': 'form-control'}),
        }
        