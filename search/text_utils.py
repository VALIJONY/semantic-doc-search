import re
import textwrap

# Klaviaturaga qarab turlicha yoziladigan tutuq belgilari
APOSTROPHES = "'‘’`´ʼʻ"


# Matnni bitta ko'rinishga keltiradi, shunda hujjat va so'rov bir xil yoziladi
def normalize_text(text):
    text = text.replace("\x00", "").replace("\xad", "")
    # Qatordan qatorga bo'lingan so'zni birlashtiradi: "hisob-\nlash" -> "hisoblash"
    text = re.sub(r"(\w)-[ \t]*\n\s*(\w)", r"\1\2", text)
    # o va g dan keyingi belgi harfning bir qismi (oʻ, gʻ), qolganlari tutuq belgisi (ʼ)
    text = re.sub(rf"([oOgG])[{APOSTROPHES}]", "\\1ʻ", text)
    text = re.sub(rf"(?<![oOgG])[{APOSTROPHES}]", "ʼ", text)
    return " ".join(text.split())


# Matnni gaplarga bo'ladi; juda uzun gap (masalan jadval) so'zlar bo'yicha kesiladi
def split_into_sentences(text, max_length):
    sentences = []
    for sentence in re.split(r"(?<=[.!?])\s+", text):
        sentences.extend(textwrap.wrap(sentence, max_length))
    return sentences


# Bo'lak oxiridan keyingi bo'lakka o'tadigan qismni oladi (so'z o'rtasidan kesmasdan)
def get_tail(chunk, overlap):
    if len(chunk) <= overlap:
        return chunk
    return chunk[-overlap:].partition(" ")[2]


# Gaplarni ~size belgilik bo'laklarga yig'adi; ma'no uzilmasligi uchun ular ustma-ust tushadi
def split_into_chunks(text, size=800, overlap=150):
    chunks = []
    current = ""
    for sentence in split_into_sentences(text, size - overlap):
        if current and len(current) + len(sentence) + 1 > size:
            chunks.append(current)
            current = get_tail(current, overlap)
        current = f"{current} {sentence}".strip()
    chunks.append(current)
    # 50 belgidan qisqa bo'laklar (sarlavha, sahifa raqami) shovqin hisoblanadi
    return [chunk for chunk in chunks if len(chunk) >= 50]
