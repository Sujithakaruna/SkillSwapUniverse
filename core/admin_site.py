from django.contrib.admin import AdminSite

class SkillSwapAdminSite(AdminSite):
    site_header = "SkillSwap Administration"
    site_title = "SkillSwap Admin"
    index_title = "Welcome, moderator"

    # Limit who can access this portal (e.g., staff OR members of a group)
    def has_permission(self, request):
        user = request.user
        if not (user.is_active and user.is_authenticated):
            return False
        # Allow superusers, or staff in "Moderators" group
        return user.is_superuser or (
            user.is_staff and user.groups.filter(name="Moderators").exists()
        )

# instance used by urls.py
admin_site = SkillSwapAdminSite(name="console_admin")
