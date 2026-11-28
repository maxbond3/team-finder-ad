from django.conf import settings
from django.contrib import admin
from django.shortcuts import redirect
from django.urls import include, path, re_path
from django.views.static import serve

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", lambda request: redirect("/projects/list/")),
    path("project/list/", lambda request: redirect("/projects/list/")),
    path("projects/", include("projects.urls")),
    path("users/", include("users.urls")),
    re_path(r"^media/(?P<path>.*)$", serve, {"document_root": settings.MEDIA_ROOT})
]
