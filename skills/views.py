from django.contrib.auth.decorators import login_required, permission_required
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from django.contrib import messages
from django.core.paginator import Paginator
from .models import SkillPost
from .forms import SkillPostForm
from .utils import recommend_matches_for_user

def post_list(request):
    q = request.GET.get("q", "").strip()
    kind = request.GET.get("kind", "").strip()              # offer / want / ""
    location = request.GET.get("location", "").strip()
    availability = request.GET.get("availability", "").strip()
    tag = request.GET.get("tag", "").strip()

    qs = SkillPost.objects.all()

    if q:
        qs = qs.filter(
            Q(title__icontains=q) |
            Q(description__icontains=q) |
            Q(tags__icontains=q) |
            Q(location__icontains=q) |
            Q(availability__icontains=q)
        )

    if kind in ("offer", "want"):
        qs = qs.filter(kind=kind)

    if location:
        qs = qs.filter(location__icontains=location)

    if availability:
        qs = qs.filter(availability__icontains=availability)

    if tag:
        # match the tag as a word within the comma-separated list
        qs = qs.filter(tags__icontains=tag)

    paginator = Paginator(qs, 6)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    ctx = {
        "posts": page_obj,
        "page_obj": page_obj,
        "q": q, "kind": kind,
        "location": location,
        "availability": availability,
        "tag": tag,
    }
    return render(request, "skills/list.html", ctx)
def post_detail(request, pk):
    post = get_object_or_404(SkillPost, pk=pk)
    is_owner = request.user.is_authenticated and post.owner_id == request.user.id
    return render(request, "skills/detail.html", {"post": post, "is_owner": is_owner})
@login_required
def post_edit(request, pk):
    post = get_object_or_404(SkillPost, pk=pk)
    if post.owner_id != request.user.id:
        messages.error(request, "You can only edit your own post.")
        return redirect("skills:detail", pk=pk)

    if request.method == "POST":
        form = SkillPostForm(request.POST, instance=post)
        if form.is_valid():
            form.save()
            messages.success(request, "Post updated.")
            return redirect("skills:detail", pk=pk)
    else:
        form = SkillPostForm(instance=post)
    return render(request, "skills/edit.html", {"form": form, "post": post})
@login_required
def post_delete(request, pk):
    post = get_object_or_404(SkillPost, pk=pk)
    if post.owner_id != request.user.id:
        messages.error(request, "You can only delete your own post.")
        return redirect("skills:detail", pk=pk)

    if request.method == "POST":
        post.delete()
        messages.success(request, "Post deleted.")
        return redirect("skills:list")

    # Optional confirm page:
    return render(request, "skills/confirm_delete.html", {"post": post})


@login_required
def post_create(request):
    if request.method == "POST":
        form = SkillPostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.owner = request.user
            post.save()
            messages.success(request, "Skill post created.")
            return redirect("skills:list")
    else:
        form = SkillPostForm()
    return render(request, "skills/create.html", {"form": form})

@login_required
def matches(request):
    recs = recommend_matches_for_user(request.user)
    return render(request, "skills/matches.html", {"posts": recs})
@permission_required("skills.view_skillpost", raise_exception=True)
def moderator_area(request):
    return render(request, "skills/moderator_area.html")

