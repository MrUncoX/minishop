from django.contrib import messages
from django.contrib.auth import get_user_model
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext_lazy as _
from django.views.decorators.http import require_POST

from config.dashboard import staff_required


@staff_required
def user_list(request):
    users = get_user_model().objects.all().order_by("username")
    query = request.GET.get("q", "").strip()
    if query:
        users = users.filter(Q(username__icontains=query) | Q(email__icontains=query))
    paginator = Paginator(users, 10)
    return render(
        request,
        "accounts/dashboard/user_list.html",
        {
            "users": paginator.get_page(request.GET.get("page")),
            "query": query,
        },
    )


@staff_required
@require_POST
def user_toggle(request, pk):
    user = get_object_or_404(get_user_model(), pk=pk)
    if user.is_superuser:
        messages.error(request, _("Superuser accounts cannot be modified here."))
    elif user.pk == request.user.pk:
        messages.error(request, _("You cannot deactivate your own account."))
    else:
        user.is_active = not user.is_active
        user.save(update_fields=["is_active"])
        messages.success(request, _("User status changed."))
    return redirect("dashboard:user_list")
