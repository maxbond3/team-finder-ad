import json

from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.core.paginator import Paginator
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_POST

from .forms import EditProfileForm, LoginForm, RegisterForm
from .models import Skill, User


def register_view(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("/projects/list/")
    else:
        form = RegisterForm()
    return render(request, "users/register.html", {"form": form})


def login_view(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        form = LoginForm(request=request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            return redirect("/projects/list/")
    else:
        form = LoginForm()
    return render(request, "users/login.html", {"form": form})


def logout_view(request: HttpRequest) -> HttpResponse:
    logout(request)
    return redirect("/projects/list/")


def user_list(request: HttpRequest) -> HttpResponse:
    users_qs = User.objects.all().order_by("-id")
    active_skill = request.GET.get("skill", "").strip()

    if active_skill:
        users_qs = users_qs.filter(skills__name=active_skill).distinct()

    paginator = Paginator(users_qs, 12)
    page_obj = paginator.get_page(request.GET.get("page"))
    all_skills = Skill.objects.all().order_by("name")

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
    if request.method == "POST":
        form = EditProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect("users:user_details", user_id=request.user.id)
    else:
        form = EditProfileForm(instance=request.user)
    return render(request, "users/edit_profile.html", {"form": form})


@login_required
def change_password(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        form = PasswordChangeForm(user=request.user, data=request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            return redirect("users:user_details", user_id=request.user.id)
    else:
        form = PasswordChangeForm(user=request.user)
    return render(request, "users/change_password.html", {"form": form})


@require_GET
def skills_autocomplete(request: HttpRequest) -> HttpResponse:
    q = request.GET.get("q", "").strip()
    if not q:
        return JsonResponse([], safe=False)
    skills = Skill.objects.filter(name__istartswith=q).order_by("name")[:10]
    data = [{"id": s.id, "name": s.name} for s in skills]
    return JsonResponse(data, safe=False)


@login_required
@require_POST
def add_user_skill(request: HttpRequest, user_id) -> HttpResponse:
    if request.user.id != user_id:
        return JsonResponse({"error": "Forbidden"}, status=403)

    try:
        payload = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    skill_id = payload.get("skill_id")
    name = (payload.get("name") or "").strip()

    created = False
    if skill_id:
        skill = get_object_or_404(Skill, pk=skill_id)
    elif name:
        skill = Skill.objects.filter(name__iexact=name).first()
        if not skill:
            skill = Skill.objects.create(name=name)
            created = True
    else:
        return JsonResponse({"error": "skill_id or name required"}, status=400)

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
        return JsonResponse({"error": "Forbidden"}, status=403)

    skill = get_object_or_404(Skill, pk=skill_id)
    if not request.user.skills.filter(pk=skill.pk).exists():
        return JsonResponse({"error": "Skill not attached"}, status=400)

    request.user.skills.remove(skill)
    return JsonResponse({"status": "ok"})
