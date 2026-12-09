import pymupdf
import pytesseract
from PIL import Image

OCR_LANGUAGES = "uzb+uzb_cyrl+rus"


# Skan sahifani 200 DPI rasmga aylantirib, matnini Tesseract bilan o'qiydi
def ocr_page(page):
    picture = page.get_pixmap(dpi=200)
    image = Image.frombytes("RGB", (picture.width, picture.height), picture.samples)
    return pytesseract.image_to_string(image, lang=OCR_LANGUAGES)


# PDF'dan sahifama-sahifa matn oladi: (sahifa raqami, matn, OCR ishlatildimi)
def extract_pages(path):
    pages = []
    with pymupdf.open(path) as pdf:
        for number, page in enumerate(pdf, start=1):
            text = page.get_text()
            # 20 belgidan kam matn chiqsa, bu skan sahifa
            used_ocr = len(text.strip()) < 20
            if used_ocr:
                text = ocr_page(page)
            pages.append((number, text, used_ocr))
    return pages
