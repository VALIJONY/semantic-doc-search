from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase, TestCase

from .models import Document
from .searching import to_percent
from .text_utils import highlight, normalize_text, split_into_chunks


class NormalizeTextTests(SimpleTestCase):
    # Tutuq belgisi qanday yozilsa ham natija bir xil bo'lishi kerak
    def test_apostrophes_give_same_result(self):
        for variant in ["o'zbek", "o‘zbek", "o`zbek", "o’zbek", "oʻzbek"]:
            self.assertEqual(normalize_text(variant), "oʻzbek")

    # o va g dan keyin bo'lmagan belgi tutuq belgisiga aylanadi
    def test_tutuq_belgisi(self):
        self.assertEqual(normalize_text("ma'no"), "maʼno")

    # Bo'lingan so'z birlashadi, ortiqcha bo'shliqlar yo'qoladi
    def test_hyphen_and_spaces(self):
        self.assertEqual(normalize_text("hisob-\nlash   tartibi\n\n"), "hisoblash tartibi")


class SplitIntoChunksTests(SimpleTestCase):
    # Uzun matn bir nechta, hajmi cheklangan bo'laklarga bo'linadi
    def test_long_text(self):
        text = "Xodimning maoshi har oy hisoblanadi va toʻlanadi. " * 60
        chunks = split_into_chunks(text.strip())
        self.assertGreater(len(chunks), 3)
        self.assertTrue(all(len(chunk) <= 900 for chunk in chunks))

    # Nuqtasiz juda uzun matn ham bo'laklanadi
    def test_text_without_sentences(self):
        chunks = split_into_chunks("jadval " * 500)
        self.assertTrue(all(len(chunk) <= 900 for chunk in chunks))

    # Qisqa shovqin tashlab yuboriladi
    def test_short_noise_dropped(self):
        self.assertEqual(split_into_chunks("12-bet"), [])


class HighlightTests(SimpleTestCase):
    # So'z boshi mos kelsa ajratiladi, HTML teglar esa zararsizlantiriladi
    def test_highlight(self):
        html = highlight("<b> Maoshni hisoblash", "maosh")
        self.assertEqual(html, "&lt;b&gt; <mark>Maoshni</mark> hisoblash")


class PercentTests(SimpleTestCase):
    # Masofa 0.2 bo'lsa o'xshashlik 80.0%
    def test_to_percent(self):
        self.assertEqual(to_percent(0.2), 80.0)


class ViewTests(TestCase):
    # Bosh sahifa ochiladi
    def test_index(self):
        self.assertEqual(self.client.get("/").status_code, 200)

    # PDF bo'lmagan fayl bazaga yozilmaydi
    def test_non_pdf_rejected(self):
        file = SimpleUploadedFile("hisobot.txt", b"matn")
        response = self.client.post("/upload/", {"files": file}, follow=True)
        self.assertContains(response, "faqat PDF")
        self.assertEqual(Document.objects.count(), 0)
