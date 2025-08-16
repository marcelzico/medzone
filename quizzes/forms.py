from django import forms
from django.forms import DateTimeInput, inlineformset_factory
from .models import MCQQuiz, QAQuiz, MCQ, QuestionAnswer, QAAttempt, MCQAttempt
from lecon.models import Unite, Chapter
from django.contrib import messages         



# MCQInlineFormset = inlineformset_factory(
#     Chapter,
#     MCQ,
#     extra=10,
#     max_num=20,
#     fields = ['question', 'option1', 'option2', 'option3', 'option4', 'correct_option', 'explanation', 'time_limit'],
#     widgets = {
#             'question': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
#             'option1': forms.TextInput(attrs={'class': 'form-control'}),
#             'option2': forms.TextInput(attrs={'class': 'form-control'}),
#             'option3': forms.TextInput(attrs={'class': 'form-control'}),
#             'option4': forms.TextInput(attrs={'class': 'form-control'}),
#             'explanation': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),

#         }
# )


class MCQForm(forms.ModelForm):
    class Meta:
        model = MCQ
        fields = ['question', 'option1', 'option2', 'option3', 'option4', 'correct_option', 'explanation', 'time_limit']
        widgets = {
            # 'question': forms.Textarea(attrs={'rows': 3}),
            # 'explanation': forms.Textarea(attrs={'rows': 3}),
            'question': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'option1': forms.TextInput(attrs={'class': 'form-control'}),
            'option2': forms.TextInput(attrs={'class': 'form-control'}),
            'option3': forms.TextInput(attrs={'class': 'form-control'}),
            'option4': forms.TextInput(attrs={'class': 'form-control'}),
            'explanation': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),

        }

class QAForm(forms.ModelForm):
    class Meta:
        model = QuestionAnswer
        fields = ['question', 'sample_answer', 'time_limit']
        widgets = {
            'question': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'sample_answer': forms.Textarea(attrs={'rows': 5, 'class': 'form-control'}),
        }


class BaseQuizForm:
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        if self.user and self.user.is_authenticated and self.user.is_teacher:
            self.filter_querysets()

    def filter_querysets(self):
        # Get all chapters created by this teacher
        teacher_chapters = Chapter.objects.filter(ue__created_by=self.user)
        self.fields['chapters'].queryset = teacher_chapters
        
        # For questions, we need to handle differently for MCQ and QA
        if hasattr(self, 'get_question_model'):
            question_model = self.get_question_model()
            self.fields['questions'].queryset = question_model.objects.filter(
                chapter__in=teacher_chapters
            )

class MCQQuizForm(BaseQuizForm, forms.ModelForm):
    def get_question_model(self):
        from quizzes.models import MCQ
        return MCQ
    
    # In your forms.py
    def clean(self):
        cleaned_data = super().clean()
        start_date = cleaned_data.get('start_date')
        end_date = cleaned_data.get('end_date')
        
        if start_date and end_date and start_date >= end_date:
            raise forms.ValidationError("End date must be after start date")
        
        return cleaned_data

    class Meta:
        model = MCQQuiz
        fields = ['title', 'description', 'chapters', 'questions', 
                 'time_limit', 'max_attempts', 'score_to_pass', 'start_date', 'end_date']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'start_date': DateTimeInput(attrs={'type': 'datetime-local'}),
            'end_date': DateTimeInput(attrs={'type': 'datetime-local'}),
            'description': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            # 'chapter': forms.SelectMultiple(attrs={'class': 'form-select'}),
            # 'questions': forms.SelectMultiple(attrs={'class': 'form-select'}),

        }

class QAQuizForm(BaseQuizForm, forms.ModelForm):
    def get_question_model(self):
        from quizzes.models import QuestionAnswer
        return QuestionAnswer
    
    # In your forms.py
    def clean(self):
        cleaned_data = super().clean()
        start_date = cleaned_data.get('start_date')
        end_date = cleaned_data.get('end_date')
        
        if start_date and end_date and start_date >= end_date:
            raise forms.ValidationError("End date must be after start date")
        
        return cleaned_data

    class Meta:
        model = QAQuiz
        fields = ['title', 'description', 'chapters', 'questions',
                 'time_limit', 'max_attempts', 'score_to_pass', 'start_date', 'end_date']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'start_date': DateTimeInput(attrs={'type': 'datetime-local'}),
            'end_date': DateTimeInput(attrs={'type': 'datetime-local'}),
            'description': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            # 'chapter': forms.SelectMultiple(attrs={'class': 'form-select'}),
            # 'questions': forms.SelectMultiple(attrs={'class': 'form-select'}),

        }


class QAAttemptForm (forms.ModelForm):
    class Meta:
        model = QAAttempt
        fields = ['answers']



class CSVUploadForm(forms.Form):
    csv_file = forms.FileField(label='Select a CSV file')


