import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
application = get_wsgi_application()

# Model server ishga tushishida yuklanadi, birinchi qidiruv kutib qolmasligi uchun
from search.embeddings import get_model  # noqa: E402  (Django sozlangandan keyin)

get_model()
