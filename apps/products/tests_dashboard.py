import shutil
import tempfile
from io import BytesIO

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import translation
from PIL import Image

from apps.categories.models import Category
from apps.products.models import Brand, Product

TEST_MEDIA_ROOT = tempfile.mkdtemp(prefix="minishop-dashboard-media-")


def en_url(name, *args):
    with translation.override("en"):
        return reverse("dashboard:" + name, args=args)


def make_category(slug="category", name_en="Category"):
    return Category.objects.create(
        name_fa="Fa Category",
        name_en=name_en,
        slug=slug,
        description_fa="Fa description",
        description_en="En description",
    )


def make_brand(slug="brand", name_en="Brand"):
    return Brand.objects.create(
        name_fa="Fa Brand",
        name_en=name_en,
        slug=slug,
    )


def make_product(category, **kwargs):
    defaults = {
        "name_fa": "Fa Product",
        "name_en": "Product",
        "slug": "product",
        "description_fa": "Fa description",
        "description_en": "En description",
        "category": category,
        "price": "1000.00",
        "discount": 25,
        "stock": 5,
        "is_active": True,
    }
    defaults.update(kwargs)
    return Product.objects.create(**defaults)


def make_image(name="image.png"):
    buffer = BytesIO()
    Image.new("RGB", (10, 10), color="blue").save(buffer, format="PNG")
    buffer.seek(0)
    return SimpleUploadedFile(name, buffer.read(), content_type="image/png")


def product_data(category, brand, **kwargs):
    data = {
        "name_fa": "Fa Managed",
        "name_en": "Managed Product",
        "slug": "managed-product",
        "description_fa": "Fa text",
        "description_en": "En text",
        "category": category.pk,
        "brand": brand.pk,
        "price": "1000.00",
        "discount": "25",
        "stock": "5",
        "is_active": "on",
    }
    data.update(kwargs)
    return data


@override_settings(MEDIA_ROOT=TEST_MEDIA_ROOT)
class DashboardProductTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(TEST_MEDIA_ROOT, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        from django.contrib.auth import get_user_model

        user = get_user_model().objects.create_user(
            username="manager",
            email="manager@example.com",
            password="Str0ng!Pass123",
            is_staff=True,
        )
        self.client.force_login(user)
        self.category = make_category()
        self.brand = make_brand()

    def test_product_list_and_pagination(self):
        for index in range(12):
            make_product(
                self.category,
                slug="product-" + str(index),
                name_en="Product " + str(index),
            )
        response = self.client.get(en_url("product_list"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["products"].paginator.num_pages, 2)
        self.assertEqual(len(response.context["products"].object_list), 10)

    def test_product_search_and_filters(self):
        make_product(self.category, slug="alpha", name_en="Alpha Product")
        other_category = make_category("other", "Other Category")
        make_product(
            other_category,
            slug="beta",
            name_en="Beta Product",
            is_active=False,
        )
        search = self.client.get(en_url("product_list"), {"q": "Alpha"})
        self.assertContains(search, "Alpha Product")
        self.assertNotContains(search, "Beta Product")
        filtered = self.client.get(
            en_url("product_list"), {"category": "other", "active": "0"}
        )
        self.assertContains(filtered, "Beta Product")
        self.assertNotContains(filtered, "Alpha Product")

    def test_create_and_edit_product(self):
        response = self.client.post(
            en_url("product_create"), product_data(self.category, self.brand)
        )
        self.assertEqual(response.status_code, 302)
        product = Product.objects.get(slug="managed-product")
        self.assertEqual(str(product.price), "1000.00")
        self.assertEqual(product.discounted_price.__class__.__name__, "Decimal")
        edit = self.client.post(
            en_url("product_edit", product.pk),
            product_data(self.category, self.brand, name_en="Renamed Product"),
        )
        self.assertEqual(edit.status_code, 302)
        product.refresh_from_db()
        self.assertEqual(product.name_en, "Renamed Product")

    def test_invalid_product_rejected(self):
        response = self.client.post(
            en_url("product_create"),
            product_data(self.category, self.brand, price="0", discount="150"),
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Product.objects.filter(slug="managed-product").exists())

    def test_image_upload_and_validation(self):
        product = make_product(self.category, slug="image-target")
        upload = self.client.post(
            en_url("product_edit", product.pk),
            product_data(
                self.category,
                self.brand,
                slug="image-target",
                name_en="Image Product",
                image=make_image(),
            ),
        )
        self.assertEqual(upload.status_code, 302)
        product.refresh_from_db()
        self.assertTrue(product.image.name.startswith("products/"))
        bad = self.client.post(
            en_url("product_edit", product.pk),
            product_data(
                self.category,
                self.brand,
                slug="image-target",
                image=SimpleUploadedFile("bad.txt", b"nope", content_type="text/plain"),
            ),
        )
        self.assertEqual(bad.status_code, 200)
        self.assertIn("image", bad.context["form"].errors)

    def test_image_removal(self):
        product = make_product(self.category, slug="remove-image", image=make_image())
        response = self.client.post(en_url("product_image_remove", product.pk))
        self.assertEqual(response.status_code, 302)
        product.refresh_from_db()
        self.assertFalse(product.image)

    def test_product_activation(self):
        product = make_product(self.category, slug="toggle")
        self.client.post(en_url("product_toggle", product.pk))
        product.refresh_from_db()
        self.assertFalse(product.is_active)
        self.client.post(en_url("product_toggle", product.pk))
        product.refresh_from_db()
        self.assertTrue(product.is_active)


@override_settings(MEDIA_ROOT=TEST_MEDIA_ROOT)
class DashboardBrandTests(TestCase):
    def setUp(self):
        from django.contrib.auth import get_user_model

        user = get_user_model().objects.create_user(
            username="manager",
            email="manager@example.com",
            password="Str0ng!Pass123",
            is_staff=True,
        )
        self.client.force_login(user)

    def test_brand_list_create_edit_toggle(self):
        make_brand()
        response = self.client.get(en_url("brand_list"))
        self.assertContains(response, "Brand")
        created = self.client.post(
            en_url("brand_create"),
            {"name_fa": "Fa New", "name_en": "New Brand", "slug": "new-brand", "is_active": "on"},
        )
        self.assertEqual(created.status_code, 302)
        brand = Brand.objects.get(slug="new-brand")
        edited = self.client.post(
            en_url("brand_edit", brand.pk),
            {
                "name_fa": "Fa New",
                "name_en": "Renamed Brand",
                "slug": "new-brand",
                "is_active": "on",
            },
        )
        self.assertEqual(edited.status_code, 302)
        brand.refresh_from_db()
        self.assertEqual(brand.name_en, "Renamed Brand")
        self.client.post(en_url("brand_toggle", brand.pk))
        brand.refresh_from_db()
        self.assertFalse(brand.is_active)

    def test_relationships_remain_intact(self):
        category = make_category()
        brand = make_brand()
        product = make_product(category, brand=brand)
        self.client.post(en_url("brand_toggle", brand.pk))
        product.refresh_from_db()
        self.assertEqual(product.brand, brand)
        self.assertFalse(product.brand.is_active)
