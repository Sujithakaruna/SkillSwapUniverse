import stripe
from decimal import Decimal
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from skills.models import SkillPost

stripe.api_key = settings.STRIPE_SECRET_KEY

@login_required
def checkout(request, post_id):
    # Get the post and basic guards
    post = get_object_or_404(SkillPost, pk=post_id)
    if post.owner_id == request.user.id:
        return redirect("skills:detail", post.id)  # can't pay yourself
    if not post.price or post.price <= 0:
        return redirect("skills:detail", post.id)  # nothing to pay
    if (post.kind or "").lower() != "offer":
        return redirect("skills:detail", post.id)  # pay only for offers

    amount = int(Decimal(post.price) * 100)  # paise
    success_url = request.build_absolute_uri(
        reverse("payments:success")
    ) + "?session_id={CHECKOUT_SESSION_ID}"
    cancel_url = request.build_absolute_uri(reverse("payments:cancel"))

    session = stripe.checkout.Session.create(
        mode="payment",
        success_url=success_url,
        cancel_url=cancel_url,
        line_items=[{
            "quantity": 1,
            "price_data": {
                "currency": settings.STRIPE_CURRENCY,
                "unit_amount": amount,
                "product_data": {
                    "name": f"{post.title} (by @{post.owner.username})"
                },
            },
        }],
        customer_email=request.user.email or None,
        metadata={
            "post_id": str(post.id),
            "buyer": request.user.username,
            "seller": post.owner.username,
        },
    )
    return redirect(session.url)

def success(request):
    return render(request, "payments/success.html")

def cancel(request):
    return render(request, "payments/cancel.html")
