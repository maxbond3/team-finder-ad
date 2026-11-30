import json
from http import HTTPStatus

from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_POST

from team_finder.constants import SKILLS_AUTOCOMPLETE_LIMIT
from team_finder.utils import get_paginated_page

from .forms import EditProfileForm, LoginForm, RegisterForm
from .models import Skill, User


def register_view(request: HttpRequest) -> HttpResponse:
    form = RegisterForm(request.POST or None)
    if not form.is_valid():
        return render(request, "users/register.html", {"form": form})

    user = form.save()
    login(request, user)
    return redirect("/projects/list/")


def login_view(request: HttpRequest) -> HttpResponse:
    form = LoginForm(request=request, data=request.POST or None)
    if not form.is_valid():
        return render(request, "users/login.html", {"form": form})

    login(request, form.get_user())
    return redirect("/projects/list/")


def logout_view(request: HttpRequest) -> HttpResponse:
    logout(request)
    return redirect("/projects/list/")


def user_list(request: HttpRequest) -> HttpResponse:
    users_queryset = User.objects.all()
    active_skill = request.GET.get("skill", "").strip()

    if active_skill:
        users_queryset = users_queryset.filter(skills__name=active_skill).distinct()

    page_obj = get_paginated_page(users_queryset, request.GET.get("page"))
    all_skills = Skill.objects.all()

    context = {
        "participants": page_obj,
        "page_obj": page_obj,
        "all_skills": all_skills,
        "active_skill": active_skill,
    }
    return render(request, "users/participants.html", context)


def user_details(request: HttpRequest, user_id) -> HttpResponse:
    profile_user = get_object_or_404(
        User.objects.prefetch_related("skills", "owned_projects__participants"),
        pk=user_id,
    )
    return render(request, "users/user-details.html", {"user": profile_user})


@login_required
def edit_profile(request: HttpRequest) -> HttpResponse:
    form = EditProfileForm(request.POST or None, request.FILES or None, instance=request.user)
    if not form.is_valid():
        return render(request, "users/edit_profile.html", {"form": form})

    form.save()
    return redirect("users:user_details", user_id=request.user.id)


@login_required
def change_password(request: HttpRequest) -> HttpResponse:
    form = PasswordChangeForm(user=request.user, data=request.POST or None)
    if not form.is_valid():
        return render(request, "users/change_password.html", {"form": form})

    user = form.save()
    update_session_auth_hash(request, user)
    return redirect("users:user_details", user_id=request.user.id)


@require_GET
def skills_autocomplete(request: HttpRequest) -> HttpResponse:
    query = request.GET.get("q", "").strip()
    if not query:
        return JsonResponse([], safe=False)

    skills = Skill.objects.filter(name__istartswith=query)[:SKILLS_AUTOCOMPLETE_LIMIT]
    data = [{"id": skill.id, "name": skill.name} for skill in skills]
    return JsonResponse(data, safe=False)


@login_required
@require_POST
def add_user_skill(request: HttpRequest, user_id) -> HttpResponse:
    if request.user.id != user_id:
        return JsonResponse({"error": "Forbidden"}, status=HTTPStatus.FORBIDDEN)

    try:
        payload = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=HTTPStatus.BAD_REQUEST)

    skill_id = payload.get("skill_id")
    name = (payload.get("name") or "").strip()

    if skill_id:
        skill = get_object_or_404(Skill, pk=skill_id)
        created = False
    elif name:
        skill, created = Skill.objects.get_or_create(name__iexact=name, defaults={"name": name})
    else:
        return JsonResponse({"error": "skill_id or name required"}, status=HTTPStatus.BAD_REQUEST)

    added = not request.user.skills.filter(pk=skill.pk).exists()
    if added:
        request.user.skills.add(skill)

    return JsonResponse(
        {
            "id": skill.id,
            "name": skill.name,
            "skill_id": skill.id,
            "created": created,
            "added": added,
        }
    )


@login_required
@require_POST
def remove_user_skill(request: HttpRequest, user_id, skill_id) -> HttpResponse:
    if request.user.id != user_id:
        return JsonResponse({"error": "Forbidden"}, status=HTTPStatus.FORBIDDEN)

    skill = get_object_or_404(Skill, pk=skill_id)
    if not request.user.skills.filter(pk=skill.pk).exists():
        return JsonResponse({"error": "Skill not attached"}, status=HTTPStatus.BAD_REQUEST)

    request.user.skills.remove(skill)
    return JsonResponse({"status": "ok"})
