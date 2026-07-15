from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect


def role_required(*allowed_roles):
    """
    Restrict a view to users in one of the given Django Group names.
    Usage: @role_required("Admin", "Manager")
    """

    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def wrapped(request, *args, **kwargs):
            user_groups = set(request.user.groups.values_list("name", flat=True))
            if not user_groups.intersection(allowed_roles):
                messages.error(request, "You don't have permission to access that page.")
                return redirect("dashboard")
            return view_func(request, *args, **kwargs)

        return wrapped

    return decorator