from django.conf import settings
from django.db import models
from pgvector.django import VectorField


class Document(models.Model):
    STATUS_CHOICES = [
        ("pending", "Navbatda"),
        ("processing", "Qayta ishlanmoqda"),
        ("ready", "Tayyor"),
        ("error", "Xato"),
    ]
    title = models.CharField(max_length=255)  # asl fayl nomi
    file = models.FileField(upload_to="pdfs/")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    page_count = models.IntegerField(default=0)
    chunk_count = models.IntegerField(default=0)
    ocr_pages = models.IntegerField(default=0)  # nechta sahifa OCR orqali o'qildi
    error_message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    # Jadvalda va /status/ da ko'rinadigan holat matni (bir joyda yozilishi uchun)
    def status_text(self):
        label = self.get_status_display()
        if self.status == "ready" and self.ocr_pages:
            return f"{label} (OCR: {self.ocr_pages} sahifa)"
        if self.status == "error":
            return f"{label}: {self.error_message}"
        return label


class Chunk(models.Model):
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name="chunks")
    page_number = models.IntegerField()  # 1 dan boshlanadi
    text = models.TextField()  # ko'rsatiladigan matn
    embedding = VectorField(dimensions=settings.EMBEDDING_DIMENSIONS)
