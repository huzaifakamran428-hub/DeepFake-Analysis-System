from django.contrib import admin
from .models import DeepfakeDataset, Profile

admin.site.register(DeepfakeDataset)
admin.site.register(Profile)