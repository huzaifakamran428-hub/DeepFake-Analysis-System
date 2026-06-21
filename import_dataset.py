import os
import django
import pandas as pd

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "deepfake_analytics.settings")
django.setup()

from core.models import DeepfakeDataset

csv_file = "Deepfake_Detection_Dataset_2026.csv"

df = pd.read_csv(csv_file)

for _, row in df.iterrows():
    DeepfakeDataset.objects.update_or_create(
        image_id=row["image_id"],
        defaults={
            "image_url": row["image_url"],
            "label": row["label"],
            "label_numeric": row["label_numeric"],
            "category": row["category"],
            "gender": row["gender"],
            "age_group": row["age_group"],
            "source": row["source"],
            "fake_method": row["fake_method"],
            "image_quality": row["image_quality"],
            "resolution": row["resolution"],
            "confidence_score": row["confidence_score"],
            "detection_difficulty": row["detection_difficulty"],
            "dataset_split": row["dataset_split"],
            "date_collected": row["date_collected"],
            "version": row["version"],
            "year": row["year"],
        }
    )

print("Dataset imported successfully!")