from django.contrib import admin
from django.http import FileResponse, HttpResponse
from django.conf import settings
from django.urls import include, path, re_path


def frontend(request):
    index = settings.BASE_DIR / "frontend/dist/index.html"
    if index.exists():
        return FileResponse(index.open("rb"), content_type="text/html; charset=utf-8")
    return HttpResponse("Соберите интерфейс: cd frontend && npm install && npm run build. "
                        "Для разработки используйте npm run dev.", status=503, content_type="text/plain; charset=utf-8")


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("core.api_urls")),
    re_path(r"^(?!api/|admin/|static/).*$", frontend),
]
