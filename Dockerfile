FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 HF_HOME=/opt/models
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

# Model build vaqtida yuklanadi. Faqat kerakli fayllar ko'chiriladi,
# shunda boshqa kod o'zgarsa model qaytadan yuklanmaydi
ARG EMBEDDING_MODEL=BAAI/bge-m3
ENV EMBEDDING_MODEL=$EMBEDDING_MODEL DISABLE_SAFETENSORS_CONVERSION=1
COPY manage.py ./
COPY config config
COPY search/__init__.py search/apps.py search/models.py search/embeddings.py search/
COPY search/management/__init__.py search/management/
COPY search/management/commands/__init__.py search/management/commands/download_model.py search/management/commands/
RUN python manage.py download_model
# Shundan keyin model faqat lokal fayllardan o'qiladi, internet kerak emas
ENV HF_HUB_OFFLINE=1

COPY . .
RUN python manage.py collectstatic --noinput
