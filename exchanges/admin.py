from django.contrib import admin
from .models import ExchangeRequest, Message, Review 

@admin.register(ExchangeRequest)
class ExchangeRequestAdmin(admin.ModelAdmin):
    list_display = ("post", "from_user", "to_user", "status", "created", "updated")
    list_filter = ("status", "created")
    search_fields = ("post__title", "from_user__username", "to_user__username")

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ("request", "sender", "created")
    search_fields = ("body",)
@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("request", "reviewer", "reviewee", "rating", "created")
    list_filter = ("rating", "created")
    search_fields = ("comment", "reviewer__username", "reviewee__username", "request__post__title")