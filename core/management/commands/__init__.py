from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType

class Command(BaseCommand):
    help = "Create 'moderator' group with permissions on SkillPost."

    def handle(self, *args, **options):
        # Import here so it resolves after apps are loaded
        from skills.models import SkillPost

        moderator, _ = Group.objects.get_or_create(name="moderator")

        ct = ContentType.objects.get_for_model(SkillPost)
        perms = Permission.objects.filter(content_type=ct)
        moderator.permissions.add(*perms)

        try:
            view_user = Permission.objects.get(codename="view_user", content_type__app_label="auth")
            moderator.permissions.add(view_user)
        except Permission.DoesNotExist:
            pass

        self.stdout.write(self.style.SUCCESS("Groups/permissions initialized."))
