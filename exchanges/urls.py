from django.urls import path
from . import views

app_name = "exchanges"

urlpatterns = [
    path("inbox/", views.inbox, name="inbox"),
    path("outbox/", views.outbox, name="outbox"),
    path("<int:request_id>/", views.detail, name="detail"),
    path("<int:request_id>/accept/", views.accept, name="accept"),
    path("<int:request_id>/decline/", views.decline, name="decline"),
    path("create/<int:post_id>/", views.create_request, name="create"),
    # NEW:
    path("<int:request_id>/schedule/", views.schedule, name="schedule"),
    path("<int:request_id>/ics/", views.ics, name="ics"),
    path("<int:request_id>/complete/", views.complete, name="complete"),
    path("<int:request_id>/review/", views.leave_review, name="review"),
]
