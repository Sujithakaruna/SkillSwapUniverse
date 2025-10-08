from django.conf import settings
from django.db import models
from django.db.models import Q


class SkillPost(models.Model):
    OFFER = "offer"
    WANT = "want"
    KIND_CHOICES = [(OFFER, "Offer"), (WANT, "Want")]

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="skill_posts")
    kind = models.CharField(max_length=10, choices=KIND_CHOICES, default=OFFER)
    title = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    tags = models.CharField(max_length=255, blank=True, help_text="Comma-separated keywords")
    location = models.CharField(max_length=120, blank=True)
    availability = models.CharField(max_length=120, blank=True, help_text="e.g. Weekends, Evenings")
    created = models.DateTimeField(auto_now_add=True)
    price = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    class Meta:
        constraints = [
            models.CheckConstraint(
                name="price_only_for_offers",
                check=Q(kind="offer") | Q(price__isnull=True),
            )
        ]

    def __str__(self):
        return f"{self.get_kind_display()}: {self.title} by {self.owner.username}"
    @property
    def tag_list(self):
        if not self.tags:
            return []
        return [t.strip() for t in self.tags.split(",") if t.strip()]

    price = models.DecimalField(
    max_digits=8, decimal_places=2, null=True, blank=True,
    help_text="Session price (INR). Leave blank if free.")
