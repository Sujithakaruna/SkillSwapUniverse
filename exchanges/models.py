from django.conf import settings
from django.db import models
from django.utils import timezone
from skills.models import SkillPost
from django.db.models import Q
from django import forms

class ExchangeRequest(models.Model):
    PENDING = "pending"
    ACCEPTED = "accepted"
    DECLINED = "declined"
    COMPLETED = "completed"
    CANCELED = "canceled"
    STATUS_CHOICES = [
        (PENDING, "Pending"),
        (ACCEPTED, "Accepted"),
        (DECLINED, "Declined"),
        (COMPLETED, "Completed"),
        (CANCELED, "Canceled"),
    ]
    scheduled_time = models.DateTimeField(null=True, blank=True)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    post = models.ForeignKey(SkillPost, on_delete=models.CASCADE, related_name="requests")
    from_user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="sent_requests")
    to_user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="received_requests")
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default=PENDING)
    initial_message = models.TextField(blank=True)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    scheduled_time = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ["-updated"]
        constraints = [
            models.CheckConstraint(check=~models.Q(from_user=models.F("to_user")), name="request_not_self"),
        ]

    def __str__(self):
        return f"{self.post.title} ({self.from_user} → {self.to_user}) [{self.status}]"

    @property
    def is_participant(self):
        # noop helper, use .user_is_participant(user) below
        return True

    def user_is_participant(self, user):
        return user and (user == self.from_user or user == self.to_user)

class Message(models.Model):
    request = models.ForeignKey(ExchangeRequest, on_delete=models.CASCADE, related_name="messages")
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    body = models.TextField()
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created"]

    def __str__(self):
        return f"Msg by {self.sender} at {self.created:%Y-%m-%d %H:%M}"
class Review(models.Model):
    request = models.ForeignKey("ExchangeRequest", on_delete=models.CASCADE, related_name="reviews")
    reviewer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="given_reviews")
    reviewee = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="received_reviews")
    rating = models.PositiveSmallIntegerField(choices=[(i, str(i)) for i in range(1, 6)])
    comment = models.TextField(blank=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [("request", "reviewer")]  # one review per reviewer per request
        ordering = ["-created"]

    def __str__(self):
        return f"{self.reviewer} → {self.reviewee} ({self.rating})"