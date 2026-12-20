from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext_lazy as _
from django.views.decorators.http import require_POST

from config.dashboard import staff_required

from .dashboard_forms import DashboardCategoryForm
from .models import Category


@staff_required
def category_list(request):
    return render(
        request,
        "categories/dashboard/category_list.html",
        {"categories": Category.objects.all()},
    )


@staff_required
def category_form(request, pk=None):
    category = get_object_or_404(Category, pk=pk) if pk else None
    if request.method == "POST":
        form = DashboardCategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, _("Category saved."))
            return redirect("dashboard:category_list")
    else:
        form = DashboardCategoryForm(instance=category)
    return render(
        request,
        "categories/dashboard/category_form.html",
        {"form": form, "category": category},
    )


@staff_required
@require_POST
def category_toggle(request, pk):
    category = get_object_or_404(Category, pk=pk)
    category.is_active = not category.is_active
    category.save(update_fields=["is_active", "updated_at"])
    messages.success(request, _("Category status changed."))
    return redirect("dashboard:category_list")
