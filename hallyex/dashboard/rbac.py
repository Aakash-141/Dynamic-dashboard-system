"""
Utility helpers for RBAC checks.
"""
from functools import wraps
from django.shortcuts import redirect
from django.http import HttpResponseForbidden


def role_required(*group_names):
    """Decorator: allows access only to users whose group is in group_names."""
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('login')
            user_groups = set(request.user.groups.values_list('name', flat=True))
            # Superusers bypass all role checks
            if request.user.is_superuser:
                return view_func(request, *args, **kwargs)
            if user_groups & set(group_names):
                return view_func(request, *args, **kwargs)
            return HttpResponseForbidden(render_403(request))
        return _wrapped_view
    return decorator


def permission_required_custom(perm):
    """Decorator: checks Django permission codename."""
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('login')
            if request.user.is_superuser or request.user.has_perm(perm):
                return view_func(request, *args, **kwargs)
            return HttpResponseForbidden(render_403(request))
        return _wrapped_view
    return decorator


def login_required_custom(view_func):
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        return view_func(request, *args, **kwargs)
    return _wrapped


def render_403(request):
    from django.template.loader import render_to_string
    return render_to_string('403.html', {'user': request.user}, request=request)


def get_user_role(user):
    """Returns the primary role name of a user, or None."""
    groups = list(user.groups.values_list('name', flat=True))
    if user.is_superuser:
        return 'Admin'
    return groups[0] if groups else None
