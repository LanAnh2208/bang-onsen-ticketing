from functools import wraps
from django.shortcuts import redirect
from django.core.exceptions import PermissionDenied


def role_required(allowed_roles):
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('pos:login')

            has_valid_role = (
                request.user.is_superuser
                or getattr(request.user, 'role', None) in allowed_roles
            )
            if not request.user.is_active or not has_valid_role:
                raise PermissionDenied("Bạn không có quyền truy cập vào phân hệ này.")

            return view_func(request, *args, **kwargs)
        return _wrapped_view
    return decorator