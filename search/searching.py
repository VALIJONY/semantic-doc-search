from pgvector.django import CosineDistance

from .embeddings import embed_query
from .models import Chunk
from .text_utils import highlight, normalize_text


# Kosinus masofani o'xshashlik foiziga aylantiradi: 0.2 -> 80.0
def to_percent(distance):
    return round((1 - distance) * 100, 1)


# So'rovga ma'nosi eng yaqin bo'laklarni topadi (faqat tayyor hujjatlardan)
def search(query, limit=10):
    query = normalize_text(query)
    query_vector = embed_query(query)
    chunks = list(
        Chunk.objects.filter(document__status="ready")
        .select_related("document")  # fayl nomi uchun alohida so'rov ketmasin
        .annotate(distance=CosineDistance("embedding", query_vector))
        .order_by("distance")[:limit]
    )
    for chunk in chunks:
        chunk.percent = to_percent(chunk.distance)
        chunk.html = highlight(chunk.text, query)
    return chunks
