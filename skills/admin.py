from django.contrib import admin
from .models import SkillPost

@admin.register(SkillPost)
class SkillPostAdmin(admin.ModelAdmin):
    list_display = ("title", "kind", "owner", "location", "created")
    search_fields = ("title", "description", "tags", "owner__username")
    list_filter = ("kind", "location", "created")
from core.admin_site import admin_site
admin_site.register(SkillPost, SkillPostAdmin)