from django.core.management.base import BaseCommand

from search.embeddings import get_model


class Command(BaseCommand):
    help = "Embedding modelini yuklab oladi (Docker build vaqtida ishlatiladi)"
    requires_system_checks = []

    # Model bir marta yuklab olinadi va image ichida qoladi
    def handle(self, *args, **options):
        get_model()
        self.stdout.write("Model tayyor")
