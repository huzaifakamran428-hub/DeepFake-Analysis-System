from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class DeepfakeDataset(models.Model):
    image_id = models.IntegerField(unique=True)
    image_url = models.URLField(max_length=1000)
    label = models.CharField(max_length=50)
    label_numeric = models.IntegerField()
    category = models.CharField(max_length=100)
    gender = models.CharField(max_length=50)
    age_group = models.CharField(max_length=50)
    source = models.CharField(max_length=100)
    fake_method = models.CharField(max_length=100)
    image_quality = models.CharField(max_length=50)
    resolution = models.CharField(max_length=50)
    confidence_score = models.FloatField()
    detection_difficulty = models.CharField(max_length=50)
    dataset_split = models.CharField(max_length=20)
    date_collected = models.DateField(null=True, blank=True)
    version = models.CharField(max_length=20)
    year = models.IntegerField()

    def __str__(self):
        return f"{self.image_id} - {self.label}"
    

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)

    phone = models.CharField(max_length=20, blank=True)
    profile_image = models.ImageField(upload_to='profiles/', blank=True, null=True)
    address = models.TextField(blank=True)

    def __str__(self):
        return self.user.username   
    
@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)