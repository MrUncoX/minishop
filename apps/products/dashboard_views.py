from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext_lazy as _
from django.views.decorators.http import require_POST

from apps.categories.models import Category
from config.dashboard import staff_required

from .dashboard_forms import DashboardBrandForm, DashboardProductForm
from .models import Brand, Product


@staff_required
def product_list(request):
    products = Product.objects.select_related("category", "brand")
    query = request.GET.get("q", "").strip()
    category_slug = request.GET.get("category", "")
    brand_slug = request.GET.get("brand", "")
    active = request.GET.get("active", "")
    if query:
        products = products.filter(
            Q(name_fa__icontains=query)
            | Q(name_en__icontains=query)
            | Q(slug__icontains=query)
        )
    if category_slug:
        products = products.filter(category__slug=category_slug)
    if brand_slug:
        products = products.filter(brand__slug=brand_slug)
    if active in ("1", "0"):
        products = products.filter(is_active=(active == "1"))
    paginator = Paginator(products, 10)
    return render(
        request,
        "products/dashboard/product_list.html",
        {
            "products": paginator.get_page(request.GET.get("page")),
            "categories": Category.objects.all(),
            "brands": Brand.objects.all(),
            "query": query,
            "category_slug": category_slug,
            "brand_slug": brand_slug,
            "active": active,
        },
    )


@staff_required
def product_form(request, pk=None):
    product = get_object_or_404(Product, pk=pk) if pk else None
    if request.method == "POST":
        form = DashboardProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            old_image = product.image if product else None
            saved = form.save(commit=False)
            if form.cleaned_data["remove_image"]:
                if saved.image:
                    saved.image.delete(save=False)
                saved.image = None
            elif old_image and saved.image and old_image.name != saved.image.name:
                old_image.delete(save=False)
            saved.save()
            messages.success(request, _("Product saved."))
            return redirect("dashboard:product_list")
    else:
        form = DashboardProductForm(instance=product)
    return render(
        request,
        "products/dashboard/product_form.html",
        {"form": form, "product": product},
    )


@staff_required
@require_POST
def product_toggle(request, pk):
    product = get_object_or_404(Product, pk=pk)
    product.is_active = not product.is_active
    product.save(update_fields=["is_active", "updated_at"])
    messages.success(request, _("Product status changed."))
    return redirect("dashboard:product_list")


@staff_required
@require_POST
def product_image_remove(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if product.image:
        product.image.delete(save=False)
        product.image = None
        product.save(update_fields=["image", "updated_at"])
    messages.success(request, _("Product image removed."))
    return redirect("dashboard:product_edit", pk=pk)


@staff_required
def brand_list(request):
    return render(
        request,
        "products/dashboard/brand_list.html",
        {"brands": Brand.objects.all()},
    )


@staff_required
def brand_form(request, pk=None):
    brand = get_object_or_404(Brand, pk=pk) if pk else None
    if request.method == "POST":
        form = DashboardBrandForm(request.POST, instance=brand)
        if form.is_valid():
            form.save()
            messages.success(request, _("Brand saved."))
            return redirect("dashboard:brand_list")
    else:
        form = DashboardBrandForm(instance=brand)
    return render(
        request,
        "products/dashboard/brand_form.html",
        {"form": form, "brand": brand},
    )


@staff_required
@require_POST
def brand_toggle(request, pk):
    brand = get_object_or_404(Brand, pk=pk)
    brand.is_active = not brand.is_active
    brand.save(update_fields=["is_active", "updated_at"])
    messages.success(request, _("Brand status changed."))
    return redirect("dashboard:brand_list")
