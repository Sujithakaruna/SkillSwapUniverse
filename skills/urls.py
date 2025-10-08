from django.urls import path
from . import views

app_name = "skills"
urlpatterns = [
    path("", views.post_list, name="list"),
    path("create/", views.post_create, name="create"),
    path("<int:pk>/", views.post_detail, name="detail"),
    path("<int:pk>/edit/", views.post_edit, name="edit"),
    path("<int:pk>/delete/", views.post_delete, name="delete"),
    path("matches/", views.matches, name="matches"),
    path("moderator/", views.moderator_area, name="moderator"),
]
