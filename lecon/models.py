from django.db import models
from utilisateur.models import User

class Unite(models.Model):
    SEMESTRE = (
        ('S1', 'S1'),
        ('S2', 'S2'),
    )
    LEVEL_CHOICES = [
        ('', 'Choisir niveau'),
        ('paces', 'PACES'),
        ('2ème année', '2ème année'),
        ('3ème année', '3ème année'),
        ('4ème année', '4ème année'),
        ('5ème année', '5ème année'),
        ('6ème année', '6ème année'),
    ]

    title = models.CharField(max_length=200)
    level = models.CharField(("Niveau"), max_length=50, choices=LEVEL_CHOICES,  default="4ème année")
    semester = models.CharField(("Semestre"), max_length=50, choices=SEMESTRE)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='subjects_created')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.title
    
    class Meta:
        verbose_name = "Unité d'enseignement"
        verbose_name_plural = "Unités d'enseignement"
    
    @classmethod
    def can_create(cls, user):
        return user.is_teacher or user.is_superuser

class Chapter(models.Model):
    ue = models.ForeignKey(Unite, on_delete=models.CASCADE, related_name='chapters')
    title = models.CharField(max_length=200)
    prof = models.CharField(("Nom du prof. "), max_length=200, blank=True, null=True)
    order = models.PositiveIntegerField()
    is_active = models.BooleanField(("Actif"), default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    
    class Meta:
        ordering = ['order']
        unique_together = ['ue', 'order']
        verbose_name = "Chapitre"
        verbose_name_plural = "Chapitres"
    
    # @classmethod
    # def can_create(cls, user):
    #     return user.is_teacher or user.is_superuser
    
    def __str__(self):
        return f"{self.ue.title} - {self.title}"
    

class EnrollmentRequest(models.Model):
    PENDING = 'P'
    APPROVED = 'A'
    REJECTED = 'R'
    STATUS_CHOICES = [
        (PENDING, 'Pending'),
        (APPROVED, 'Approved'),
        (REJECTED, 'Rejected'),
    ]
    
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    unite = models.ManyToManyField(Unite, blank=True)
    status = models.CharField(max_length=1, choices=STATUS_CHOICES, default=PENDING)
    requested_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(null=True, blank=True)
    processed_by = models.ForeignKey(User, null=True, blank=True, 
                                   on_delete=models.SET_NULL, 
                                   related_name='processed_enrollments')
    
    def __str__(self):
        return str(self.student) + ' - '+ self.status
    