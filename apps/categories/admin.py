from django.contrib import admin

from .models import Category


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name_en", "name_fa", "slug", "is_active", "updated_at")
    list_filter = ("is_active",)
    search_fields = ("name_en", "name_fa", "slug")
    prepopulated_fields = {"slug": ("name_en",)}
