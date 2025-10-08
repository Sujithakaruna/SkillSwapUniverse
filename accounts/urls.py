from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = "accounts"

urlpatterns = [
    # signup + profile
    path("signup/", views.signup, name="signup"),
    path("profile/", views.profile, name="profile"),

    # login/logout
    path("login/", auth_views.LoginView.as_view(
        template_name="accounts/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),

    # admin-only user management
    path("manage/", views.manage_users, name="manage_users"),
    path("delete/<int:user_id>/", views.delete_user, name="delete_user"),
    path("toggle/<int:user_id>/", views.toggle_active_user, name="toggle_active_user"),

    # 🔐 password reset flow
    path("password-reset/", auth_views.PasswordResetView.as_view(
        template_name="accounts/password_reset_form.html"), name="password_reset"),
    path("password-reset/done/", auth_views.PasswordResetDoneView.as_view(
        template_name="accounts/password_reset_done.html"), name="password_reset_done"),
    path("reset/<uidb64>/<token>/", auth_views.PasswordResetConfirmView.as_view(
        template_name="accounts/password_reset_confirm.html"), name="password_reset_confirm"),
    path("reset/done/", auth_views.PasswordResetCompleteView.as_view(
        template_name="accounts/password_reset_complete.html"), name="password_reset_complete"),
    path("logout/", views.logout_get, name="logout"),
    path("activate/<uidb64>/<token>/", views.activate, name="activate"),
    path("resend-activation/", views.resend_activation, name="resend_activation"),
    path("leaderboard/", views.leaderboard, name="leaderboard"),
]
