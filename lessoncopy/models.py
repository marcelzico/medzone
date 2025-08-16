from django.db import models
from lecon.models import Chapter

# Create your models here.
NIVEAU_CHOICES = [
    ("1", "1"),
    ("2", "2"),
    ("3", "3"),
    ("4", "4"),
    ("5", "5"),
    ("6", "6"),
    ("7", "7"),
    ("8", "8"),
    ("9", "9"),
]

class Copy (models.Model):
    chapter = models.ForeignKey (Chapter, on_delete=models.CASCADE)
    heading_level = models.CharField (max_length=50, choices=NIVEAU_CHOICES, verbose_name="Niveau titre", blank=True, null=True)
    heading = models.CharField (max_length=1000, verbose_name="Titre", blank=True, null=True)
    is_qe = models.BooleanField ("Etre question d'examen",default=False, null=True, blank=True)
    content = models.TextField (verbose_name="Contenant", blank=True, null=True)
    explanation = models.TextField (verbose_name="Explication", blank=True, null=True)
    image = models.ImageField(upload_to="lessons/", blank=True, null=True)
    caption = models.TextField(("Légende"), blank=True, null=True)
    table = models.JSONField(blank=True, null=True)  
 
    def __str__(self) -> str:
        return f"{self.chapter} - {self.heading}" or "Pas de titre"
    
    class Meta:
        verbose_name_plural = "Prise de note en salle"
        
          

class Importer (models.Model):
    FILE_TYPES = [
        ('docx', 'Word Document'),
        ('pptx', 'PowerPoint'),
        ('pdf', 'PDF'),
    ]
    chapter = models.ForeignKey(Chapter, on_delete=models.CASCADE, default=1)
    file_type = models.CharField(max_length=50, choices=FILE_TYPES)
    file = models.FileField(upload_to='lessons/uploads/words/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.file} - {self.uploaded_at}"
    
    class Meta:
        verbose_name = "Document word importé"
        verbose_name_plural = "Documents words importés"