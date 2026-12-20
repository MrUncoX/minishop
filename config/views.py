from django.shortcuts import render

from apps.products.models import Product


def home(request):
    recent_products = Product.objects.filter(is_active=True).select_related(
        "category", "brand"
    )[:4]
    return render(request, "home.html", {"recent_products": recent_products})
