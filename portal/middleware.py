from django.shortcuts import redirect
from django.utils.cache import add_never_cache_headers


class StaffVerification:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = request.user
        if (
            user.is_authenticated
            and (user.is_staff or user.is_superuser)
            and not user.is_verified()
            and request.path not in ("/verify/", "/logout/", "/portal.css")
        ):
            return redirect("verify")
        response = self.get_response(request)
        if user.is_authenticated:
            add_never_cache_headers(response)
        return response
