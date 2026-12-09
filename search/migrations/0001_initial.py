import django.db.models.deletion
import pgvector.django
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = []

    operations = [
        # Avval pgvector kengaytmasi yoqiladi, keyin vektorli jadval yaratiladi
        pgvector.django.VectorExtension(),
        migrations.CreateModel(
            name="Document",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=255)),
                ("file", models.FileField(upload_to="pdfs/")),
                ("status", models.CharField(choices=[("pending", "Navbatda"), ("processing", "Qayta ishlanmoqda"), ("ready", "Tayyor"), ("error", "Xato")], default="pending", max_length=20)),
                ("page_count", models.IntegerField(default=0)),
                ("chunk_count", models.IntegerField(default=0)),
                ("ocr_pages", models.IntegerField(default=0)),
                ("error_message", models.TextField(blank=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
        ),
        migrations.CreateModel(
            name="Chunk",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("page_number", models.IntegerField()),
                ("text", models.TextField()),
                ("embedding", pgvector.django.VectorField(dimensions=settings.EMBEDDING_DIMENSIONS)),
                ("document", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="chunks", to="search.document")),
            ],
        ),
    ]
