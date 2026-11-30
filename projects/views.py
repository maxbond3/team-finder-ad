from http import HTTPStatus

from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse, HttpResponseForbidden, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from team_finder.utils import get_paginated_page

from .forms import ProjectForm
from .models import Project


def project_list(request: HttpRequest) -> HttpResponse:
    projects_queryset = Project.objects.select_related("owner").prefetch_related("participants")
    page_obj = get_paginated_page(projects_queryset, request.GET.get("page"))

    context = {
        "projects": page_obj,
        "page_obj": page_obj,
    }
    return render(request, "projects/project_list.html", context)


def project_details(request: HttpRequest, project_id) -> HttpResponse:
    project = get_object_or_404(
        Project.objects.select_related("owner").prefetch_related("participants"),
        pk=project_id,
    )
    return render(request, "projects/project-details.html", {"project": project})


@login_required
def create_project(request: HttpRequest) -> HttpResponse:
    form = ProjectForm(request.POST or None)
    if not form.is_valid():
        return render(request, "projects/create-project.html", {"form": form})

    project = form.save(commit=False)
    project.owner = request.user
    project.save()
    project.participants.add(request.user)
    return redirect("projects:project_details", project_id=project.id)


@login_required
def edit_project(request: HttpRequest, project_id) -> HttpResponse:
    project = get_object_or_404(Project, pk=project_id)
    if project.owner_id != request.user.id:
        return HttpResponseForbidden("Редактировать проект может только автор.")

    form = ProjectForm(request.POST or None, instance=project)
    if not form.is_valid():
        return render(request, "projects/create-project.html", {"form": form})

    form.save()
    return redirect("projects:project_details", project_id=project.id)


@login_required
@require_POST
def complete_project(request: HttpRequest, project_id) -> HttpResponse:
    project = get_object_or_404(Project, pk=project_id)
    if project.owner_id != request.user.id or project.status != Project.Status.OPEN:
        return JsonResponse({"status": "error"}, status=HTTPStatus.FORBIDDEN)

    project.status = Project.Status.CLOSED
    project.save(update_fields=["status"])
    return JsonResponse({"status": "ok", "project_status": project.status})


@login_required
@require_POST
def toggle_participate(request: HttpRequest, project_id) -> HttpResponse:
    project = get_object_or_404(Project, pk=project_id)
    if project.owner_id == request.user.id:
        return JsonResponse({"status": "error"}, status=HTTPStatus.BAD_REQUEST)

    if project.participants.filter(pk=request.user.id).exists():
        project.participants.remove(request.user)
        is_participant = False
    else:
        project.participants.add(request.user)
        is_participant = True

    return JsonResponse({"status": "ok", "participant": is_participant})
