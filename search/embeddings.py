from django.conf import settings

_model = None


# Model bir marta yuklanadi va xotirada qoladi (har so'rovda qayta yuklanmasligi uchun)
def get_model():
    global _model
    if _model is None:
        # Import shu yerda: kutubxona og'ir, testlar uni yuklamasligi kerak
        from sentence_transformers import SentenceTransformer

        _model = SentenceTransformer(settings.EMBEDDING_MODEL, device="cpu")
    return _model


# "query: " / "passage: " prefikslari faqat e5 modellari uchun kerak
def add_prefix(prefix, text):
    return prefix + text if "e5" in settings.EMBEDDING_MODEL else text


# Hujjat bo'laklarini vektorga aylantiradi
def embed_passages(texts):
    inputs = [add_prefix("passage: ", text) for text in texts]
    return get_model().encode(inputs, batch_size=32, normalize_embeddings=True)


# Qidiruv so'rovini vektorga aylantiradi
def embed_query(text):
    return get_model().encode(add_prefix("query: ", text), normalize_embeddings=True)
