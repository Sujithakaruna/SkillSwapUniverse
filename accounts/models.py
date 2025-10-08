from django.conf import settings
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver

def avatar_upload_to(instance, filename):
    return f"avatars/user_{instance.user_id}/{filename}"

class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    bio = models.TextField(blank=True)
    avatar = models.ImageField(upload_to=avatar_upload_to, blank=True, null=True)
    location = models.CharField(max_length=120, blank=True)
    availability = models.CharField(max_length=120, blank=True, help_text="e.g. Weekends, Evenings")
    website = models.URLField(blank=True)
    linkedin = models.URLField(blank=True)
    github = models.URLField(blank=True)
    # Optional: quick “skills” summary text for now
    skills = models.CharField(max_length=255, blank=True, help_text="Comma-separated, e.g. Python, Guitar")

    def __str__(self):
        return f"Profile({self.user.username})"
    # add this field
        # add this field
    points = models.PositiveIntegerField(default=0)

    # add this helper
    @property
    def badge(self):
        p = self.points
        if p >= 200:   return "Expert"
        if p >= 50:    return "Skilled"
        return "Beginner"



@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_or_update_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)
    else:
        # Ensure a profile exists even if users were created before this feature
        Profile.objects.get_or_create(user=instance)
# add this field
points = models.PositiveIntegerField(default=0)
