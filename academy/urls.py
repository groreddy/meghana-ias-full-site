from django.contrib import admin
from django.contrib.auth import views as auth
from django.urls import path
from portal import accounts, public, views

urlpatterns = [
    path("", public.asset, {"name": "index.html"}),
    *[
        path(name, public.asset, {"name": name})
        for name in (
            "index.html",
            "site.js",
            "styles.css",
            "portal.css",
            "assets/exam-cover.png",
            "assets/meghana-ias-logo.png",
        )
    ],
    path("api/documents", public.documents),
    path("download/<path:name>", public.download),
    path("admin/", admin.site.urls),
    path(
        "login/",
        auth.LoginView.as_view(
            template_name="form.html",
            authentication_form=accounts.LoginForm,
            extra_context={"title": "Sign in", "action": "Sign in"},
        ),
        name="login",
    ),
    path("logout/", auth.LogoutView.as_view(), name="logout"),
    path("register/", accounts.register, name="register"),
    path("activate/", accounts.activate, name="activate"),
    path("verify/", accounts.verify, name="verify"),
    path("reset/", accounts.Recovery.as_view(), name="password_reset"),
    path(
        "reset/sent/",
        auth.PasswordResetDoneView.as_view(
            template_name="form.html",
            extra_context={
                "title": "Check your email",
                "note": "If an account matches, a reset link will arrive shortly.",
            },
        ),
        name="password_reset_done",
    ),
    path(
        "reset/<uidb64>/<token>/",
        auth.PasswordResetConfirmView.as_view(
            template_name="form.html",
            extra_context={"title": "Choose a new password", "action": "Save password"},
        ),
        name="password_reset_confirm",
    ),
    path(
        "reset/done/",
        auth.PasswordResetCompleteView.as_view(
            template_name="form.html", extra_context={"title": "Password updated"}
        ),
        name="password_reset_complete",
    ),
    path("portal/", views.dashboard, name="portal"),
    path("enroll/<int:pk>/", views.enroll, name="enroll"),
    path("material/<int:pk>/", views.material, name="material"),
    path("test/<int:pk>/", views.take, name="take"),
    path("teach/<int:pk>/", views.manage, name="manage"),
    path("teach/<int:pk>/new/", views.edit_exam, name="new"),
    path("teach/<int:pk>/<int:exam_id>/", views.edit_exam, name="edit"),
]
