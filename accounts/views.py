from collections import Counter

from django.contrib import messages
from django.contrib.auth import get_user_model, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Avg, Count
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode

from .forms import ProfileForm, SignUpForm
from .models import Profile
from .tokens import email_activation_token

from skills.models import SkillPost
from exchanges.models import ExchangeRequest, Review

User = get_user_model()

def staff_only(user):
    return user.is_staff

def resend_activation(request):
    if request.method == "POST":
        email = request.POST.get("email", "").strip()
        if not email:
            messages.error(request, "Please enter your email.")
            return redirect("accounts:resend_activation")

        try:
            user = User.objects.get(email__iexact=email)
        except User.DoesNotExist:
            # Don’t leak which emails exist
            messages.info(request, "If an account exists, we’ve sent the activation email.")
            return redirect("accounts:resend_activation")

        if user.is_active:
            messages.success(request, "This account is already active. You can log in.")
            return redirect("accounts:login")

        # Build and send activation email again
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = email_activation_token.make_token(user)
        activate_url = request.build_absolute_uri(
            reverse("accounts:activate", args=[uid, token])
        )

        subject = "Activate your SkillSwap account"
        message = render_to_string("accounts/email/activation_email.txt", {
            "user": user,
            "activate_url": activate_url,
        })
        user.email_user(subject, message)

        messages.success(request, "We’ve sent you a new activation email.")
        return redirect("accounts:login")

    # GET: show the form
    return render(request, "accounts/resend_activation.html")

def signup(request):
    if request.user.is_authenticated:
        messages.info(request, "You’re already logged in.")
        return redirect("core:home")

    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            user.is_active = False   # require email verification
            user.save()

            # build activation email
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = email_activation_token.make_token(user)
            activate_url = request.build_absolute_uri(
                reverse("accounts:activate", args=[uid, token])
            )
            subject = "Activate your SkillSwap account"
            message = render_to_string("accounts/email/activation_email.txt", {
                "user": user,
                "activate_url": activate_url,
            })
            user.email_user(subject, message)

            messages.success(request, "Account created! Check your email to activate your account.")
            return redirect("accounts:login")
    else:
        form = SignUpForm()
    return render(request, "accounts/signup.html", {"form": form})

def activate(request, uidb64, token):
    User = get_user_model()
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except Exception:
        user = None

    if user is not None and email_activation_token.check_token(user, token):
        user.is_active = True
        user.save()
        messages.success(request, "Your email has been verified. You can now log in.")
        return redirect("accounts:login")
    else:
        messages.error(request, "Activation link is invalid or expired.")
        return redirect("core:home")

@login_required
def profile(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated.")
            return redirect("accounts:profile")
    else:
        form = ProfileForm(instance=profile)

    my_posts = SkillPost.objects.filter(owner=request.user).order_by("-created")[:10]
    avg_rating = Review.objects.filter(reviewee=request.user).aggregate(avg=Avg("rating"))["avg"]
    recent_reviews = Review.objects.select_related("reviewer").filter(reviewee=request.user)[:5]

    return render(
        request,
        "accounts/profile.html",
        {
            "form": form,
            "profile": profile,
            "my_posts": my_posts,
            "avg_rating": avg_rating,
            "recent_reviews": recent_reviews,
        },
    )

@user_passes_test(staff_only)  # only staff can view
def admin_dashboard(request):
    User = get_user_model()

    # Users
    total_users = User.objects.count()
    active_users = User.objects.filter(is_active=True).count()
    staff_users  = User.objects.filter(is_staff=True).count()
    recent_signups = User.objects.order_by("-date_joined")[:10]

    # Posts
    total_posts = SkillPost.objects.count()
    kind_counts = SkillPost.objects.values("kind").annotate(c=Count("id"))
    offers = next((k["c"] for k in kind_counts if k["kind"] == "offer"), 0)
    wants  = next((k["c"] for k in kind_counts if k["kind"] == "want"), 0)

    # Top posts by requests
    top_requested_posts = (
        SkillPost.objects.annotate(reqs=Count("requests"))
        .order_by("-reqs", "-created")[:10]
    )

    # Exchanges by status
    status_rows = ExchangeRequest.objects.values("status").annotate(c=Count("id"))
    status_map = {r["status"]: r["c"] for r in status_rows}
    ex_total   = sum(status_map.values())
    ex_pending = status_map.get("pending", 0)
    ex_accepted = status_map.get("accepted", 0)
    ex_declined = status_map.get("declined", 0)
    ex_completed = status_map.get("completed", 0)
    ex_canceled = status_map.get("canceled", 0)

    # Leaderboard (points)
    top_users = Profile.objects.select_related("user").order_by("-points", "user__username")[:10]

    # Top tags (split comma-separated tags in Python)
    tags_counter = Counter()
    for s in SkillPost.objects.values_list("tags", flat=True):
        if not s:
            continue
        for t in (x.strip() for x in s.split(",") if x.strip()):
            tags_counter[t] += 1
    top_tags = tags_counter.most_common(10)

    ctx = {
        "total_users": total_users,
        "active_users": active_users,
        "staff_users": staff_users,
        "recent_signups": recent_signups,

        "total_posts": total_posts,
        "offers": offers,
        "wants": wants,
        "top_requested_posts": top_requested_posts,

        "ex_total": ex_total,
        "ex_pending": ex_pending,
        "ex_accepted": ex_accepted,
        "ex_declined": ex_declined,
        "ex_completed": ex_completed,
        "ex_canceled": ex_canceled,

        "top_users": top_users,
        "top_tags": top_tags,
    }
    return render(request, "accounts/admin_dashboard.html", ctx)
 # staff == admin/moderator access
@user_passes_test(staff_only)
def manage_users(request):
    # do not show superusers to avoid accidental deletion
    users = User.objects.filter(is_superuser=False).order_by("-date_joined")
    return render(request, "accounts/manage_users.html", {"users": users})

@user_passes_test(staff_only)
def delete_user(request, user_id):
    if request.method == "POST":
        user = get_object_or_404(User, pk=user_id, is_superuser=False)
        user.delete()
        messages.success(request, "User deleted.")
    return redirect("accounts:manage_users")

@user_passes_test(staff_only)
def toggle_active_user(request, user_id):
    if request.method == "POST":
        user = get_object_or_404(User, pk=user_id, is_superuser=False)
        user.is_active = not user.is_active
        user.save()
        state = "activated" if user.is_active else "deactivated"
        messages.info(request, f"User {user.username} {state}.")
    return redirect("accounts:manage_users")
def logout_get(request):
    logout(request)
    return redirect("core:home")
def leaderboard(request):
    from .models import Profile
    top = Profile.objects.select_related("user").order_by("-points", "user__username")[:20]
    return render(request, "accounts/leaderboard.html", {"top": top})