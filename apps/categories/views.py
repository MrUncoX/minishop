from django.shortcuts import get_object_or_404, render

from .models import Category


def category_list(request):
    categories = Category.objects.filter(is_active=True)
    return render(request, "categories/category_list.html", {"categories": categories})


def category_detail(request, slug):
    category = get_object_or_404(Category, slug=slug, is_active=True)
    return render(request, "categories/category_detail.html", {"category": category})
