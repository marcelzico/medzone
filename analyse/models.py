from django.db import models
from utilisateur.models import User
from lecon.models import Unite, Chapter

class StudySession(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='study_sessions')
    subject = models.ForeignKey(Unite, on_delete=models.CASCADE, related_name='study_sessions')
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    duration = models.PositiveIntegerField()  # in minutes
    chapter = models.ForeignKey(Chapter, on_delete=models.SET_NULL, null=True, blank=True)
    notes = models.TextField(blank=True)
    
    def save(self, *args, **kwargs):
        if self.start_time and self.end_time:
            self.duration = (self.end_time - self.start_time).total_seconds() // 60
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.student.username} studied {self.subject.title} for {self.duration} minutes"

class PerformanceAnalytics(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='performance_analytics')
    subject = models.ForeignKey(Unite, on_delete=models.CASCADE, related_name='performance_analytics')
    date = models.DateField()
    total_study_time = models.PositiveIntegerField(default=0)  # in minutes
    average_mcq_score = models.FloatField(null=True, blank=True)
    average_qa_score = models.FloatField(null=True, blank=True)
    chapters_completed = models.PositiveIntegerField(default=0)
    
    class Meta:
        unique_together = ['student', 'subject', 'date']
    
    def __str__(self):
        return f"Performance of {self.student.username} on {self.subject.title} on {self.date}"