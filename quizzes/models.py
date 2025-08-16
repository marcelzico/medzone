from django.db import models
from lecon.models import Chapter, Unite
from utilisateur.models import User

class MCQ(models.Model):
    chapter = models.ForeignKey(Chapter, on_delete=models.CASCADE) #, related_name='mcqs')
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    question = models.TextField()
    option1 = models.CharField(max_length=200)
    option2 = models.CharField(max_length=200)
    option3 = models.CharField(max_length=200, null=True)
    option4 = models.CharField(max_length=200, null=True)
    correct_option = models.PositiveSmallIntegerField(choices=[(1, 'Option 1'), (2, 'Option 2'), (3, 'Option 3'), (4, 'Option 4')])
    explanation = models.TextField(blank=True, null=True)
    time_limit = models.PositiveIntegerField(default=60)  # in seconds
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"MCQ for {self.chapter.title}"

class MCQResult (models.Model):
    user = models.ForeignKey (User, on_delete=models.CASCADE)
    chapter = models.ForeignKey(Chapter, on_delete=models.DO_NOTHING)
    score = models.DecimalField(decimal_places=2, max_digits=5)
    created_at = models.DateTimeField (auto_now_add=True)

    def __str__(self) :
        return f"{self.user} - {self.chapter}"
    
    class Meta:
        ordering = ["-created_at", 'user']


class QuestionAnswer(models.Model):
    chapter = models.ForeignKey(Chapter, on_delete=models.CASCADE) #, related_name='question_answers')
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    question = models.TextField()
    sample_answer = models.TextField(blank=True, null=True)
    time_limit = models.PositiveIntegerField(default=300)  # in seconds
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Q&A for {self.chapter.title}"

class QAAnswer (models.Model):
    chapter = models.ForeignKey(Chapter, verbose_name=("Chapter"), on_delete=models.CASCADE)
    question = models.ForeignKey(QuestionAnswer, verbose_name=("Question"), on_delete=models.CASCADE)
    student = models.ForeignKey(User, verbose_name=("Student"), on_delete=models.CASCADE)
    answer = models.TextField()
    created_at = models.TimeField(auto_now_add=True)

    def __str__(self):
        return str(self.question)
    
class QAResult (models.Model):
    chapter = models.ForeignKey(Chapter, verbose_name=("Chapter"), on_delete=models.CASCADE)
    student = models.ForeignKey(User, verbose_name=("Student"), on_delete=models.CASCADE)
    score = models.PositiveIntegerField()
    created_at = models.TimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student} : {self.score}%"

class MCQQuiz(models.Model):
    subject = models.ForeignKey(Unite, on_delete=models.CASCADE, related_name='mcq_quizzes')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    chapters = models.ManyToManyField(Chapter)
    questions = models.ManyToManyField(MCQ)
    time_limit = models.PositiveIntegerField()  # in minutes
    max_attempts = models.PositiveIntegerField(default=1)
    score_to_pass = models.PositiveIntegerField(("Score minimal pour passer le test"))
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.subject.title} - {self.title}"

class QAQuiz(models.Model):
    subject = models.ForeignKey(Unite, on_delete=models.CASCADE, related_name='qa_quizzes')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    chapters = models.ManyToManyField(Chapter)
    questions = models.ManyToManyField(QuestionAnswer)
    time_limit = models.PositiveIntegerField()  # in minutes
    max_attempts = models.PositiveIntegerField(default=1)
    score_to_pass = models.PositiveIntegerField(("Score minimal pour passer le test"))
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.subject.title} - {self.title}"

class MCQAttempt(models.Model):
    quiz = models.ForeignKey(MCQQuiz, on_delete=models.CASCADE, related_name='attempts')
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='mcq_attempts')
    score = models.FloatField()
    completed = models.BooleanField(default=False)
    start_time = models.DateTimeField(auto_now_add=True)
    end_time = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.student.username}'s attempt on {self.quiz.title}"

class QAAttempt(models.Model):
    quiz = models.ForeignKey(QAQuiz, on_delete=models.CASCADE, related_name='attempts')
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='qa_attempts')
    score = models.FloatField(null=True, blank=True)
    similarity_score = models.FloatField(null=True, blank=True)  # NLP similarity score
    completed = models.BooleanField(default=False)
    start_time = models.DateTimeField(auto_now_add=True)
    end_time = models.DateTimeField(null=True, blank=True)
    answers = models.JSONField(default=dict)  # Stores question IDs and student answers
    
    def __str__(self):
        return f"{self.student.username}'s attempt on {self.quiz.title}"

class StudentAnswer(models.Model):
    attempt = models.ForeignKey(QAAttempt, on_delete=models.CASCADE, related_name='student_answers')
    question = models.ForeignKey(QuestionAnswer, on_delete=models.CASCADE)
    answer = models.TextField()
    similarity_score = models.FloatField(null=True, blank=True)
    feedback = models.TextField(blank=True)
    
    def __str__(self):
        return f"Answer for {self.question.question[:50]}..."
    

class TrueFalseQuiz (models.Model):
    chapter = models.ForeignKey(Chapter, on_delete=models.CASCADE)
    created_by = models.ForeignKey(User, on_delete=models.DO_NOTHING)
    question = models.TextField()
    answer = models.BooleanField()
    time_limit = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f" {self.question[:50]}... - {self.answer}"
    
    class Meta:
        verbose_name = 'True or False quiz'
        verbose_name_plural = 'True or False quizzes'
          
class TrueFalseResult (models.Model):
    chapter = models.ForeignKey(Chapter, on_delete=models.CASCADE)
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    score = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.chapter} - {self.student} - {self.score}"
    
    class Meta:
        verbose_name = 'True or False result'
        verbose_name_plural = 'True or False results'
    