import time

from django.core.management.base import BaseCommand

from search.embeddings import get_model
from search.models import Document
from search.processing import process_document


class Command(BaseCommand):
    help = "Navbatdagi PDF hujjatlarni qayta ishlaydi"

    # Cheksiz sikl: eng eski navbatdagi hujjatni oladi, bo'lmasa 3 soniya kutadi
    def handle(self, *args, **options):
        get_model()
        # Oldingi to'xtashda chala qolgan hujjatlar navbatga qaytadi
        Document.objects.filter(status="processing").update(status="pending")
        self.stdout.write("Worker ishga tushdi")
        while True:
            document = Document.objects.filter(status="pending").order_by("created_at").first()
            if document:
                self.stdout.write(f"Qayta ishlanmoqda: {document.title}")
                process_document(document)
            else:
                time.sleep(3)
