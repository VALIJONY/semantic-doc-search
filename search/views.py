import time

from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import Document
from .searching import search

MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB


# Qidiruvni bajaradi va natijalar bilan birga sarflangan vaqtni qaytaradi
def run_search(query):
    if len(query) < 2:
        return {"search_error": "Kamida 2 ta belgi kiriting"}
    started = time.perf_counter()
    results = search(query)
    return {"results": results, "seconds": f"{time.perf_counter() - started:.2f}"}


# Bosh sahifa: hujjatlar ro'yxati, ?q= bo'lsa qidiruv natijalari ham
def index(request):
    documents = Document.objects.order_by("-created_at")
    context = {
        "documents": documents,
        "has_ready": documents.filter(status="ready").exists(),
        "query": request.GET.get("q", "").strip(),
    }
    if "q" in request.GET and context["has_ready"]:
        context.update(run_search(context["query"]))
    return render(request, "search/index.html", context)


# Hamma hujjatlar holati (sahifa har 3 soniyada shuni so'raydi)
def status_json(request):
    documents = [
        {"id": d.id, "status": d.status, "text": d.status_text(), "pages": d.page_count}
        for d in Document.objects.all()
    ]
    return JsonResponse({"documents": documents})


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
