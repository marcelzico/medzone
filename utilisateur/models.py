from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator

class User(AbstractUser):
    # User type flags
    is_student = models.BooleanField(default=False)
    is_teacher = models.BooleanField(default=False)
    
    # Profile information
    IM = models.IntegerField()
    profile_pic = models.ImageField(
        upload_to='profile_pics/', 
        null=True, 
        blank=True, 
        default="profile.png"
    )
    bio = models.TextField(blank=True)
    
    # Education information
    LEVEL_CHOICES = [
        ('', 'Choisir niveau'),
        ('paces', 'PACES'),
        ('2ème année', '2ème année'),
        ('3ème année', '3ème année'),
        ('4ème année', '4ème année'),
        ('5ème année', '5ème année'),
        ('6ème année', '6ème année'),
        ('interne', 'Interne'),
        ('docteur', 'Docteur'),
        ('autres', 'Autres'),

    ]
    level_of_study = models.CharField(max_length=20, choices=LEVEL_CHOICES, blank=True, null=True)
    institution = models.CharField(max_length=100, blank=True, null=True)
    
    # Contact information
    phone_regex = RegexValidator(
        regex=r'^\+?1?\d{9,15}$',
        message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
    )
    phone_number = models.CharField(validators=[phone_regex],max_length=17,blank=True,null=True)
    address = models.TextField(blank=True, null=True)
    city = models.CharField(max_length=50, blank=True, null=True)
    country = models.CharField(max_length=50, blank=True, null=True)
    
    # Social media links
    twitter = models.URLField(blank=True, null=True)
    facebook = models.URLField(blank=True, null=True)
    linkedin = models.URLField(blank=True, null=True)
    instagram = models.URLField(blank=True, null=True)
    
    # Permissions
    groups = models.ManyToManyField(
        'auth.Group',
        verbose_name='groups',
        blank=True,
        related_name='custom_user_set',
        related_query_name='user'
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        verbose_name='user permissions',
        blank=True,
        related_name='custom_user_set',
        related_query_name='user'
    )

    def __str__(self):
        return self.username

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()