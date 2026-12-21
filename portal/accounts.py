import secrets
import time
from hashlib import sha256

import django_otp
from django import forms
from django.contrib.auth.forms import AuthenticationForm, SetPasswordForm
from django.contrib.auth.models import User
from django.contrib.auth.views import PasswordResetView
from django.contrib.auth.decorators import login_required
from django.core.cache import cache
from django.core.mail import send_mail
from django.db import IntegrityError
from django.shortcuts import redirect, render
from django.utils.crypto import constant_time_compare, salted_hmac
from django.views.decorators.debug import sensitive_post_parameters
from django.views.decorators.http import require_http_methods


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label="Email or staff username",
        max_length=150,
        widget=forms.TextInput(attrs={"autocomplete": "username"}),
    )

    def clean_username(self):
        value = self.cleaned_data["username"]
        return value.lower() if "@" in value else value


class EmailForm(forms.Form):
    email = forms.EmailField(max_length=150)

    def clean_email(self):
        value = self.cleaned_data["email"].lower()
        User._meta.get_field("username").run_validators(value)
        return value


def allow_email(request, email):
    # Per-process guard. Production must also rate-limit at the ingress.
    ip = request.META.get("REMOTE_ADDR", "")
    for key, limit in [(ip, 15), (email.lower(), 3)]:
        bucket = "mail-" + sha256(key.encode()).hexdigest()
        cache.add(bucket, 0, 600)
        if cache.incr(bucket) > limit:
            return False
    return True


class Recovery(PasswordResetView):
    template_name = "form.html"
    email_template_name = "reset.txt"
    subject_template_name = "subject.txt"
    extra_context = {"title": "Reset password", "action": "Send reset link"}

    def form_valid(self, form):
        if not allow_email(self.request, form.cleaned_data["email"]):
            return redirect("password_reset_done")
        return super().form_valid(form)


class SignupForm(SetPasswordForm):
    code = forms.RegexField(r"^[0-9]{6}$", label="Six-digit email code", max_length=6)
    field_order = ["code", "new_password1", "new_password2"]


def screen(request, form, title, action, note=""):
    return render(
        request, "form.html", dict(form=form, title=title, action=action, note=note)
    )


@require_http_methods(["GET", "POST"])
def register(request):
    form = EmailForm(request.POST if request.method == "POST" else None)
    if form.is_valid():
        email = form.cleaned_data["email"]
        code = f"{secrets.randbelow(1000000):06}"
        if allow_email(request, email):
            if User.objects.filter(email__iexact=email).exists():
                body = "You already have an academy account. Use Forgot password to recover access."
            else:
                body = f"Your Meghana IAS Academy registration code is {code}. It expires in 10 minutes. Do not share it."
            send_mail("Meghana IAS Academy registration", body, None, [email])
        request.session["signup"] = {
            "email": email,
            "digest": salted_hmac("signup", email + code).hexdigest(),
            "expires": time.time() + 600,
            "tries": 5,
        }
        return redirect("activate")
    return screen(
        request,
        form,
        "Create a student account",
        "Email me a code",
        "Use an email address you can access.",
    )


@sensitive_post_parameters()
@require_http_methods(["GET", "POST"])
def activate(request):
    state = request.session.get("signup")
    if not state or state["expires"] < time.time() or state["tries"] <= 0:
        request.session.pop("signup", None)
        return redirect("register")
    email = state["email"]
    user = User(username=email, email=email)
    form = SignupForm(user, request.POST if request.method == "POST" else None)
    if request.method == "POST":
        state["tries"] -= 1
        request.session["signup"] = state
        if form.is_valid():
            digest = salted_hmac(
                "signup", email + form.cleaned_data["code"]
            ).hexdigest()
            if (
                constant_time_compare(state["digest"], digest)
                and not User.objects.filter(email__iexact=email).exists()
            ):
                try:
                    form.save()
                except IntegrityError:
                    form.add_error(None, "Account already exists. Try signing in.")
                else:
                    del request.session["signup"]
                    return redirect("login")
            else:
                form.add_error(
                    "code", "Check your code or sign in if you already registered."
                )
    return screen(
        request,
        form,
        "Verify your email",
        "Create account",
        f"Check {email} for instructions. Codes expire in 10 minutes. After five submissions request a new code.",
    )


class TokenForm(forms.Form):
    code = forms.RegexField(r"^[0-9]{6}$", label="Authenticator code", max_length=6)


@login_required
@sensitive_post_parameters()
def verify(request):
    user = request.user
    if not (user.is_staff or user.is_superuser) or user.is_verified():
        return redirect("portal")
    form = TokenForm(request.POST if request.method == "POST" else None)
    if form.is_valid():
        for device in django_otp.devices_for_user(user):
            verified = django_otp.verify_token(
                user, device.persistent_id, form.cleaned_data["code"]
            )
            if verified:
                request.session.cycle_key()
                django_otp.login(request, verified)
                return redirect("portal")
        form.add_error("code", "Code rejected. Wait for the next code and try again.")
    return screen(
        request,
        form,
        "Staff verification",
        "Verify",
        "Enter the code from your paired authenticator. Contact the site operator if you need to pair a device.",
    )
