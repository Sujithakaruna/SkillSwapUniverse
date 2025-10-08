from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.urls import reverse
from django.db.models import Q
from django.utils import timezone
from accounts.models import Profile
from datetime import datetime, timedelta
from django.http import HttpResponse
from accounts.models import Profile
from skills.models import SkillPost
from django.db.models import Avg
from .models import ExchangeRequest, Message, Review
from .forms import ExchangeRequestCreateForm, MessageForm, ReviewForm
from django.core.mail import send_mail
from urllib.parse import quote
from django.db import IntegrityError

@login_required
def create_request(request, post_id):
    post = get_object_or_404(SkillPost, pk=post_id)
    if post.owner_id == request.user.id:
        messages.error(request, "You can’t request your own post.")
        return redirect("skills:detail", pk=post.id)

    # Block duplicate pending request to the same post
    existing = ExchangeRequest.objects.filter(
        post=post, from_user=request.user, status=ExchangeRequest.PENDING
    ).order_by("-created").first()
    if existing:
        messages.info(request, "You already have a pending request for this post.")
        return redirect("exchanges:detail", existing.id)

    if request.method == "POST":
        form = ExchangeRequestCreateForm(request.POST)
        if form.is_valid():
            ex = form.save(commit=False)
            ex.post = post
            ex.from_user = request.user
            ex.to_user = post.owner

            try:
                ex.save()
            except IntegrityError:
                # in case you added a DB unique constraint for pending dupes
                messages.info(request, "You already requested this post recently.")
                existing = ExchangeRequest.objects.filter(
                    post=post, from_user=request.user
                ).order_by("-created").first()
                return redirect("exchanges:detail", existing.id if existing else post.id)

            # Send notification email (won't crash the request)
            subject = "New SkillSwap request"
            link = request.build_absolute_uri(reverse("exchanges:detail", args=[ex.id]))
            message = (
                f"@{request.user.username} requested your post: {post.title}\n\n"
                f"Message:\n{ex.initial_message or '(no message)'}\n\n"
                f"Open: {link}"
            )
            send_mail(subject, message, None, [ex.to_user.email], fail_silently=True)

            messages.success(request, "Request sent.")
            return redirect("exchanges:detail", ex.id)
    else:
        form = ExchangeRequestCreateForm()

    return render(request, "exchanges/create.html", {"post": post, "form": form})


@login_required
def inbox(request):
    qs = ExchangeRequest.objects.filter(to_user=request.user).order_by("-updated")
    return render(request, "exchanges/inbox.html", {"requests": qs, "box": "inbox"})

@login_required
def outbox(request):
    qs = ExchangeRequest.objects.filter(from_user=request.user).order_by("-updated")
    return render(request, "exchanges/inbox.html", {"requests": qs, "box": "outbox"})

@login_required
def detail(request, request_id):
    ex = get_object_or_404(ExchangeRequest, pk=request_id)

    # Only participants may view
    if request.user.id not in (ex.from_user_id, ex.to_user_id):
        messages.error(request, "Not allowed.")
        return redirect("skills:list")

    # Flag for template (because templates can't call functions with args)
    is_participant = True

    # Messaging form
    msg_form = MessageForm()
    if request.method == "POST" and "body" in request.POST:
        msg_form = MessageForm(request.POST)
        if msg_form.is_valid():
            m = msg_form.save(commit=False)
            m.request = ex
            m.sender = request.user
            m.save()

            # Notify the other participant (won't crash if email fails)
            recipient = ex.to_user if request.user == ex.from_user else ex.from_user
            subject = f"New message on '{ex.post.title}'"
            link = request.build_absolute_uri(reverse("exchanges:detail", args=[ex.id]))
            message_txt = (
                f"@{request.user.username} wrote:\n\n{m.body}\n\n"
                f"Open: {link}"
            )
            send_mail(subject, message_txt, None, [recipient.email], fail_silently=True)

            messages.success(request, "Message sent.")
            return redirect("exchanges:detail", request_id)

    # Build Google Calendar link (if scheduled)
    gcal_url = None
    if ex.scheduled_time:
        start_utc = timezone.localtime(ex.scheduled_time, timezone.utc)
        end_utc = start_utc + timedelta(hours=1)

        def fmt(dt): return dt.strftime("%Y%m%dT%H%M%SZ")

        title = f"SkillSwap: {ex.post.title}"
        details = (
            f"Exchange between @{ex.from_user.username} and @{ex.to_user.username}. "
            f"Open: {request.build_absolute_uri(reverse('exchanges:detail', args=[ex.id]))}"
        )
        location = ex.post.location or "Online"

        gcal_url = (
            "https://calendar.google.com/calendar/render?action=TEMPLATE"
            f"&text={quote(title)}"
            f"&dates={fmt(start_utc)}/{fmt(end_utc)}"
            f"&details={quote(details)}"
            f"&location={quote(location)}"
        )

    return render(
        request,
        "exchanges/detail.html",
        {
            "ex": ex,
            "msg_form": msg_form,
            "gcal_url": gcal_url,
            "is_participant": is_participant,
        },
    )
@login_required
def accept(request, request_id):
    ex = get_object_or_404(ExchangeRequest, pk=request_id, to_user=request.user)
    if request.method == "POST":
        ex.status = ExchangeRequest.ACCEPTED
        ex.save()
        # notify both
        subject = "Exchange accepted"
        body = f"Your exchange request for '{ex.post.title}' was accepted.\nOpen: {request.build_absolute_uri(reverse('exchanges:detail', args=[ex.id]))}"
        subject = "Exchange accepted"
        link = request.build_absolute_uri(reverse("exchanges:detail", args=[ex.id]))
        message = (
            f"Your exchange request for '{ex.post.title}' was accepted.\n"
            f"Open: {link}"
        )
        send_mail(subject, message, None, [ex.from_user.email], fail_silently=True)

        messages.success(request, "Request accepted.")
    return redirect("exchanges:detail", request_id)

@login_required
def decline(request, request_id):
    ex = get_object_or_404(ExchangeRequest, pk=request_id, to_user=request.user)
    if request.method == "POST":
        ex.status = ExchangeRequest.DECLINED
        ex.save()
        subject = "Exchange declined"
        body = f"Your exchange request for '{ex.post.title}' was declined."
        subject = "Exchange declined"
        message = f"Your exchange request for '{ex.post.title}' was declined."
        send_mail(subject, message, None, [ex.from_user.email], fail_silently=True)

        messages.info(request, "Request declined.")
    return redirect("exchanges:detail", request_id)

@login_required
def complete(request, request_id):
    ex = get_object_or_404(ExchangeRequest, pk=request_id)
    if not ex.user_is_participant(request.user):
        messages.error(request, "Not allowed.")
        return redirect("skills:list")

    if request.method == "POST":
        if ex.status != ExchangeRequest.ACCEPTED:
            messages.info(request, "You can only complete an accepted request.")
            return redirect("exchanges:detail", request_id)

        ex.status = ExchangeRequest.COMPLETED
        ex.save()

        # award points to both users
        for u in (ex.from_user, ex.to_user):
            prof, _ = Profile.objects.get_or_create(user=u)
            prof.points = (prof.points or 0) + 20   # +20 per completed exchange
            prof.save()

        messages.success(request, "Marked completed. Points awarded!")
    return redirect("exchanges:detail", request_id)
@login_required
def leave_review(request, request_id):
    ex = get_object_or_404(ExchangeRequest, pk=request_id)
    if not ex.user_is_participant(request.user):
        messages.error(request, "Not allowed.")
        return redirect("skills:list")

    if ex.status != ExchangeRequest.COMPLETED:
        messages.info(request, "You can review only after the exchange is completed.")
        return redirect("exchanges:detail", request_id)

    # determine who is being reviewed
    reviewed_user = ex.to_user if request.user == ex.from_user else ex.from_user

    # if a review by this user already exists, let them edit it
    review = Review.objects.filter(request=ex, reviewer=request.user).first()

    if request.method == "POST":
        form = ReviewForm(request.POST, instance=review)
        if form.is_valid():
            rv = form.save(commit=False)
            rv.request = ex
            rv.reviewer = request.user
            rv.reviewee = reviewed_user
            rv.save()
            messages.success(request, "Your review has been saved.")
            return redirect("exchanges:detail", request_id)
    else:
        form = ReviewForm(instance=review)

    return render(request, "exchanges/review.html", {"ex": ex, "form": form, "reviewed_user": reviewed_user, "existing": bool(review)})

@login_required
def schedule(request, request_id):
    ex = get_object_or_404(ExchangeRequest, pk=request_id)
    if not ex.user_is_participant(request.user):
        messages.error(request, "Not allowed.")
        return redirect("skills:list")

    # only allow scheduling after accepted (you can relax this if you want)
    if ex.status != ExchangeRequest.ACCEPTED:
        messages.info(request, "Schedule becomes available after the request is accepted.")
        return redirect("exchanges:detail", request_id)

    from .forms import ScheduleForm

    initial = {}
    if ex.scheduled_time:
        local_dt = timezone.localtime(ex.scheduled_time)
        initial = {
            "date": local_dt.date(),
            "time": local_dt.time().replace(microsecond=0),
            "duration_minutes": 60,
        }

    if request.method == "POST":
        form = ScheduleForm(request.POST)
        if form.is_valid():
            d = form.cleaned_data["date"]
            t = form.cleaned_data["time"]
            duration = form.cleaned_data["duration_minutes"]
            naive = datetime.combine(d, t)
            aware = timezone.make_aware(naive, timezone.get_current_timezone())
            ex.scheduled_time = aware
            ex.save()
            # notify both via email (console or SMTP depending on your settings)
            subject = "Exchange scheduled"
            when_txt = timezone.localtime(ex.scheduled_time).strftime("%Y-%m-%d %H:%M")
            link = request.build_absolute_uri(reverse("exchanges:detail", args=[ex.id]))
            body = f"The exchange '{ex.post.title}' is scheduled for {when_txt}.\nOpen: {link}"
            # notify both via email (console or SMTP depending on your settings)
            subject = "Exchange scheduled"
            when_txt = timezone.localtime(ex.scheduled_time).strftime("%Y-%m-%d %H:%M")
            link = request.build_absolute_uri(reverse("exchanges:detail", args=[ex.id]))
            message = (
                f"The exchange '{ex.post.title}' is scheduled for {when_txt}.\n"
                f"Open: {link}"
            )
            send_mail(subject, message, None, [ex.from_user.email, ex.to_user.email], fail_silently=True)

            messages.success(request, "Scheduled time saved.")
            return redirect("exchanges:detail", request_id)
    else:
        form = ScheduleForm(initial=initial)

    return render(request, "exchanges/schedule.html", {"ex": ex, "form": form})

@login_required
def ics(request, request_id):
    ex = get_object_or_404(ExchangeRequest, pk=request_id)
    if not ex.user_is_participant(request.user):
        messages.error(request, "Not allowed.")
        return redirect("skills:list")

    if not ex.scheduled_time:
        messages.info(request, "No scheduled time set yet.")
        return redirect("exchanges:detail", request_id)

    # Build a simple ICS (1-hour default)
    start = ex.scheduled_time.astimezone(timezone.utc)
    end = start + timedelta(hours=1)
    def fmt(dt): return dt.strftime("%Y%m%dT%H%M%SZ")

    uid = f"ex-{ex.id}@skillswap"
    summary = f"SkillSwap: {ex.post.title}"
    description = f"Exchange between @{ex.from_user.username} and @{ex.to_user.username}"
    location = ex.post.location or "Online"

    ics_text = "\r\n".join([
        "BEGIN:VCALENDAR",
        "PRODID:-//SkillSwap//EN",
        "VERSION:2.0",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        "BEGIN:VEVENT",
        f"UID:{uid}",
        f"DTSTAMP:{fmt(timezone.now().astimezone(timezone.utc))}",
        f"DTSTART:{fmt(start)}",
        f"DTEND:{fmt(end)}",
        f"SUMMARY:{summary}",
        f"DESCRIPTION:{description}",
        f"LOCATION:{location}",
        "END:VEVENT",
        "END:VCALENDAR",
        ""
    ])

    resp = HttpResponse(ics_text, content_type="text/calendar; charset=utf-8")
    resp["Content-Disposition"] = f'attachment; filename="skillswap-exchange-{ex.id}.ics"'
    return resp
