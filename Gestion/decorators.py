from functools import wraps
from django.shortcuts import redirect
from django.core.exceptions import PermissionDenied


def group_required(group_names, login_url="login"):
    """Decorator para restringir vistas a usuarios que pertenezcan a al menos uno de los grupos.

    Uso:
        @group_required(["Administrador", "Mesero"])
        def my_view(request):
            ...
    """

    def decorator(view_func):
        @wraps(view_func)
        def _wrapped(request, *args, **kwargs):
            user = request.user
            if not user.is_authenticated:
                return redirect(login_url)
            if user.is_superuser:
                return view_func(request, *args, **kwargs)
            if user.groups.filter(name__in=group_names).exists():
                return view_func(request, *args, **kwargs)
            raise PermissionDenied

        return _wrapped

    return decorator
