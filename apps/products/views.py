from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, render

from apps.categories.models import Category

from .models import Brand, Product


def product_list(request):
    products = Product.objects.filter(is_active=True).select_related("category", "brand")
    categories = Category.objects.filter(is_active=True)
    brands = Brand.objects.filter(is_active=True)

    query = request.GET.get("q", "").strip()
    category_slug = request.GET.get("category", "")
    brand_slug = request.GET.get("brand", "")

    if category_slug:
        products = products.filter(category__slug=category_slug, category__is_active=True)
    if brand_slug:
        products = products.filter(brand__slug=brand_slug, brand__is_active=True)
    if query:
        products = products.filter(
            Q(name_fa__icontains=query)
            | Q(name_en__icontains=query)
            | Q(description_fa__icontains=query)
            | Q(description_en__icontains=query)
        )

    params = request.GET.copy()
    params.pop("page", None)
    paginator = Paginator(products, 12)
    return render(
        request,
        "products/product_list.html",
        {
            "products": paginator.get_page(request.GET.get("page")),
            "filter_params": params.urlencode(),
            "categories": categories,
            "brands": brands,
            "query": query,
            "category_slug": category_slug,
            "brand_slug": brand_slug,
        },
    )


def product_detail(request, slug):
    product = get_object_or_404(
        Product.objects.select_related("category", "brand"),
        slug=slug,
        is_active=True,
    )
    return render(request, "products/product_detail.html", {"product": product})
