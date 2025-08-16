from django.contrib import admin
from .models import MCQ, QuestionAnswer, MCQQuiz, QAQuiz, MCQAttempt, QAAttempt, StudentAnswer, MCQResult, QAAnswer, QAResult, TrueFalseQuiz, TrueFalseResult

# Register your models here.
admin.site.register(MCQ)
admin.site.register(QuestionAnswer)
admin.site.register(MCQQuiz)
admin.site.register(QAQuiz)
admin.site.register(MCQAttempt)
admin.site.register(QAAttempt)
admin.site.register(StudentAnswer)
admin.site.register(MCQResult)
admin.site.register(QAResult)
admin.site.register(QAAnswer)
admin.site.register(TrueFalseQuiz)
admin.site.register(TrueFalseResult)