from django.contrib import admin
from django.utils.translation import gettext_lazy as _

from .models import Brand, Product


@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ("name_en", "name_fa", "slug", "is_active", "updated_at")
    list_filter = ("is_active",)
    search_fields = ("name_en", "name_fa", "slug")
    prepopulated_fields = {"slug": ("name_en",)}
    fieldsets = (
        (_("Persian content"), {"fields": ("name_fa",)}),
        (_("English content"), {"fields": ("name_en",)}),
        (_("Settings"), {"fields": ("slug", "is_active")}),
    )


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "name_en",
        "name_fa",
        "category",
        "brand",
        "price",
        "discount",
        "stock",
        "is_active",
    )
    list_filter = ("is_active", "category", "brand")
    search_fields = ("name_en", "name_fa", "slug")
    prepopulated_fields = {"slug": ("name_en",)}
    fieldsets = (
        (_("Persian content"), {"fields": ("name_fa", "description_fa")}),
        (_("English content"), {"fields": ("name_en", "description_en")}),
        (_("Relations"), {"fields": ("category", "brand", "slug")}),
        (_("Pricing and stock"), {"fields": ("price", "discount", "stock", "image", "is_active")}),
    )
