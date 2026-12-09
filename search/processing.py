from django.db import transaction

from .embeddings import embed_passages
from .models import Chunk, Document
from .pdf_utils import extract_pages
from .text_utils import normalize_text, split_into_chunks


# Hujjat maydonlarini yangilaydi. save() emas, update(): ishlov paytida
# o'chirilgan hujjat bazada qaytadan paydo bo'lmasligi uchun
def update_document(document, **fields):
    Document.objects.filter(pk=document.pk).update(**fields)


# Har sahifa alohida bo'laklanadi, shunda sahifa raqami doim aniq
def split_pages(pages):
    parts = []
    for number, text, _ in pages:
        for part in split_into_chunks(normalize_text(text)):
            parts.append((number, part))
    return parts


# Bo'laklarni vektorga aylantirib, hammasini bitta so'rov bilan yozadi
def save_chunks(document, parts):
    vectors = embed_passages([text for _, text in parts])
    chunks = [
        Chunk(document=document, page_number=number, text=text, embedding=vector)
        for (number, text), vector in zip(parts, vectors)
    ]
    with transaction.atomic():
        # Qayta urinishda dublikat bo'lmasligi uchun eski bo'laklar o'chiriladi
        Chunk.objects.filter(document=document).delete()
        Chunk.objects.bulk_create(chunks)


# PDF'ni o'qiydi, bo'laklaydi, saqlaydi va yakuniy holatni yozadi
def index_document(document):
    pages = extract_pages(document.file.path)
    parts = split_pages(pages)
    if not parts:
        raise ValueError("Fayldan matn o'qib bo'lmadi")
    save_chunks(document, parts)
    update_document(
        document,
        status="ready",
        page_count=len(pages),
        chunk_count=len(parts),
        ocr_pages=sum(used_ocr for _, _, used_ocr in pages),
    )


# Bitta hujjatni to'liq qayta ishlaydi; xato bo'lsa worker to'xtamaydi
def process_document(document):
    update_document(document, status="processing", error_message="")
    try:
        index_document(document)
    except Exception as error:
        update_document(document, status="error", error_message=str(error))
