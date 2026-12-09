import pymupdf


# PDF'dan sahifama-sahifa matn oladi: (sahifa raqami, matn, OCR ishlatildimi)
def extract_pages(path):
    pages = []
    with pymupdf.open(path) as pdf:
        for number, page in enumerate(pdf, start=1):
            pages.append((number, page.get_text(), False))
    return pages
