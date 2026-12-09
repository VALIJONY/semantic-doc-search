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


# Hujjat bo'laklarini vektorga aylantiradi (e5 modeli "passage: " prefiksini kutadi)
def embed_passages(texts):
    inputs = ["passage: " + text for text in texts]
    return get_model().encode(inputs, batch_size=32, normalize_embeddings=True)


# Qidiruv so'rovini vektorga aylantiradi (e5 modeli "query: " prefiksini kutadi)
def embed_query(text):
    return get_model().encode("query: " + text, normalize_embeddings=True)
