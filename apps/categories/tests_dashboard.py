from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import translation

from apps.categories.models import Category
from apps.products.models import Product


def en_url(name, *args):
    with translation.override("en"):
        return reverse("dashboard:" + name, args=args)


def make_category(**kwargs):
    defaults = {
        "name_fa": "Fa Category",
        "name_en": "Category",
        "slug": "category",
        "description_fa": "Fa text",
        "description_en": "En text",
    }
    defaults.update(kwargs)
    return Category.objects.create(**defaults)


class DashboardCategoryTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(
            username="manager",
            email="manager@example.com",
            password="Str0ng!Pass123",
            is_staff=True,
        )
        self.client.force_login(user)

    def test_list_create_edit_toggle(self):
        make_category()
        response = self.client.get(en_url("category_list"))
        self.assertContains(response, "Category")
        created = self.client.post(
            en_url("category_create"),
            {
                "name_fa": "Fa New",
                "name_en": "New Category",
                "slug": "new-category",
                "description_fa": "Fa text",
                "description_en": "En text",
                "is_active": "on",
            },
        )
        self.assertEqual(created.status_code, 302)
        category = Category.objects.get(slug="new-category")
        edited = self.client.post(
            en_url("category_edit", category.pk),
            {
                "name_fa": "Fa New",
                "name_en": "Renamed Category",
                "slug": "new-category",
                "description_fa": "Fa text",
                "description_en": "En text",
                "is_active": "on",
            },
        )
        self.assertEqual(edited.status_code, 302)
        category.refresh_from_db()
        self.assertEqual(category.name_en, "Renamed Category")
        self.client.post(en_url("category_toggle", category.pk))
        category.refresh_from_db()
        self.assertFalse(category.is_active)

    def test_product_relationship_remains_intact(self):
        category = make_category()
        product = Product.objects.create(
            name_fa="Fa Product",
            name_en="Product",
            slug="product",
            description_fa="Fa text",
            description_en="En text",
            category=category,
            price="100.00",
        )
        self.client.post(en_url("category_toggle", category.pk))
        product.refresh_from_db()
        self.assertEqual(product.category, category)
        self.assertFalse(product.category.is_active)
