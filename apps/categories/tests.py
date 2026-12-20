from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import translation

from .models import Category

PERSIAN_NAME = "\u062f\u0633\u062a\u0647 \u0641\u0627\u0631\u0633\u06cc"
PERSIAN_DESCRIPTION = "\u062a\u0648\u0636\u06cc\u062d\u0627\u062a \u0641\u0627\u0631\u0633\u06cc"
ENGLISH_NAME = "English Category"
ENGLISH_DESCRIPTION = "English description"


def make_category(**kwargs):
    defaults = {
        "name_fa": PERSIAN_NAME,
        "name_en": ENGLISH_NAME,
        "slug": "english-category",
        "description_fa": PERSIAN_DESCRIPTION,
        "description_en": ENGLISH_DESCRIPTION,
        "is_active": True,
    }
    defaults.update(kwargs)
    return Category.objects.create(**defaults)


class CategoryModelTests(TestCase):
    def test_category_creation(self):
        category = make_category()
        self.assertEqual(category.name_fa, PERSIAN_NAME)
        self.assertEqual(category.name_en, ENGLISH_NAME)
        self.assertEqual(category.slug, "english-category")
        self.assertTrue(category.is_active)
        self.assertIsNotNone(category.created_at)
        self.assertIsNotNone(category.updated_at)
        self.assertEqual(str(category), ENGLISH_NAME)
        self.assertEqual(
            category.get_absolute_url(),
            reverse("categories:detail", args=["english-category"]),
        )

    def test_required_field_validation(self):
        category = Category(name_fa="", name_en="", slug="")
        with self.assertRaises(ValidationError) as error:
            category.full_clean()
        self.assertIn("name_fa", error.exception.message_dict)
        self.assertIn("name_en", error.exception.message_dict)
        self.assertIn("slug", error.exception.message_dict)

    def test_slug_uniqueness(self):
        make_category()
        duplicate = Category(name_fa=PERSIAN_NAME, name_en="Other", slug="english-category")
        with self.assertRaises(ValidationError) as error:
            duplicate.full_clean()
        self.assertIn("slug", error.exception.message_dict)

    def test_localized_content_methods(self):
        category = make_category()
        with translation.override("fa"):
            self.assertEqual(category.get_name(), PERSIAN_NAME)
            self.assertEqual(category.get_description(), PERSIAN_DESCRIPTION)
        with translation.override("en"):
            self.assertEqual(category.get_name(), ENGLISH_NAME)
            self.assertEqual(category.get_description(), ENGLISH_DESCRIPTION)


class CategoryViewTests(TestCase):
    def setUp(self):
        self.active = make_category(
            slug="active-category",
            name_en="Active Category",
        )
        self.hidden = make_category(
            slug="hidden-category",
            name_en="Hidden Category",
            is_active=False,
        )

    def test_list_shows_only_active_categories(self):
        response = self.client.get("/en/categories/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Active Category")
        self.assertNotContains(response, "Hidden Category")
        self.assertEqual(list(response.context["categories"]), [self.active])

    def test_persian_list_and_detail_rendering(self):
        response = self.client.get("/categories/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, PERSIAN_NAME)
        detail = self.client.get("/categories/active-category/")
        self.assertEqual(detail.status_code, 200)
        self.assertContains(detail, PERSIAN_NAME)
        self.assertContains(detail, PERSIAN_DESCRIPTION)

    def test_english_list_and_detail_rendering(self):
        response = self.client.get("/en/categories/")
        self.assertContains(response, "Active Category")
        detail = self.client.get("/en/categories/active-category/")
        self.assertEqual(detail.status_code, 200)
        self.assertContains(detail, "Active Category")
        self.assertContains(detail, ENGLISH_DESCRIPTION)

    def test_inactive_detail_returns_404(self):
        response = self.client.get("/en/categories/hidden-category/")
        self.assertEqual(response.status_code, 404)

    def test_nonexistent_detail_returns_404(self):
        response = self.client.get("/en/categories/missing-category/")
        self.assertEqual(response.status_code, 404)
