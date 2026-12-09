from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import Document

MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB


# Bosh sahifa: yuklangan hujjatlar ro'yxati
def index(request):
    context = {"documents": Document.objects.order_by("-created_at")}
    return render(request, "search/index.html", context)


# Fayl qabul qilinmasa, sababini qaytaradi; hammasi joyida bo'lsa None
def check_file(file):
    if not file.name.lower().endswith(".pdf"):
        return f"{file.name}: faqat PDF fayl yuklash mumkin"
    if file.size > MAX_FILE_SIZE:
        return f"{file.name}: fayl hajmi 50 MB dan oshmasligi kerak"
    return None


# Fayllarni saqlaydi; ular "Navbatda" holatida worker'ni kutadi
@require_POST
def upload(request):
    files = request.FILES.getlist("files")
    if not files:
        messages.error(request, "Fayl tanlanmagan")
    for file in files:
        error = check_file(file)
        if error:
            messages.error(request, error)
        else:
            Document.objects.create(title=file.name[:255], file=file)
            messages.success(request, f"{file.name} yuklandi")
    return redirect("index")


# Hujjatni bo'laklari (CASCADE) va diskdagi PDF fayli bilan o'chiradi
@require_POST
def delete(request, document_id):
    document = get_object_or_404(Document, pk=document_id)
    document.file.delete(save=False)
    document.delete()
    messages.success(request, f"{document.title} o'chirildi")
    return redirect("index")
