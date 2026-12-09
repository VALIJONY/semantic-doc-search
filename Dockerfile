FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1
WORKDIR /app

# OCR uchun Tesseract va o'zbek (lotin, kirill), rus tillari
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
       tesseract-ocr tesseract-ocr-uzb tesseract-ocr-uzb-cyrl tesseract-ocr-rus \
    && apt-get clean

# torch'ning CPU versiyasi (GPU versiyasidan ~2 GB kichik)
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
RUN python manage.py collectstatic --noinput
