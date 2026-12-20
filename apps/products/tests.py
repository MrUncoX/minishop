import shutil
import tempfile
import re
from decimal import Decimal
from urllib.parse import parse_qs
from io import BytesIO

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError, transaction
from django.forms import ModelForm
from django.test import TestCase, override_settings
from django.utils import translation
from PIL import Image

from apps.categories.models import Category

from .models import Brand, Product

CATEGORY_FA = "\u062f\u0633\u062a\u0647 \u0641\u0627\u0631\u0633\u06cc"
BRAND_FA = "\u0628\u0631\u0646\u062f \u0641\u0627\u0631\u0633\u06cc"
PRODUCT_FA = "\u0645\u062d\u0635\u0648\u0644 \u0641\u0627\u0631\u0633\u06cc"
DESCRIPTION_FA = "\u062a\u0648\u0636\u06cc\u062d\u0627\u062a \u0641\u0627\u0631\u0633\u06cc"
TEST_MEDIA_ROOT = tempfile.mkdtemp(prefix="minishop-test-media-")


class ProductForm(ModelForm):
    class Meta:
        model = Product
        fields = "__all__"


def make_category(**kwargs):
    defaults = {"name_fa": CATEGORY_FA, "name_en": "Category One", "slug": "category-one"}
    defaults.update(kwargs)
    return Category.objects.create(**defaults)


def make_brand(**kwargs):
    defaults = {"name_fa": BRAND_FA, "name_en": "Brand One", "slug": "brand-one", "is_active": True}
    defaults.update(kwargs)
    return Brand.objects.create(**defaults)


def make_product(**kwargs):
    if "category" not in kwargs:
        kwargs["category"] = make_category(slug="category-for-" + kwargs.get("slug", "product-one"))
    defaults = {
        "name_fa": PRODUCT_FA,
        "name_en": "Product One",
        "slug": "product-one",
        "description_fa": DESCRIPTION_FA,
        "description_en": "English description",
        "price": Decimal("1000.00"),
        "discount": 0,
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


class BrandModelTests(TestCase):
    def test_brand_creation(self):
        brand = make_brand()
        self.assertEqual(brand.name_fa, BRAND_FA)
        self.assertEqual(brand.name_en, "Brand One")
        self.assertTrue(brand.is_active)
        self.assertIsNotNone(brand.created_at)
        self.assertIsNotNone(brand.updated_at)
        self.assertEqual(str(brand), "Brand One")

    def test_required_fields(self):
        brand = Brand(name_fa="", name_en="", slug="")
        with self.assertRaises(ValidationError) as error:
            brand.full_clean()
        self.assertIn("name_fa", error.exception.message_dict)
        self.assertIn("name_en", error.exception.message_dict)
        self.assertIn("slug", error.exception.message_dict)

    def test_slug_uniqueness(self):
        make_brand()
        duplicate = Brand(name_fa=BRAND_FA, name_en="Other", slug="brand-one")
        with self.assertRaises(ValidationError) as error:
            duplicate.full_clean()
        self.assertIn("slug", error.exception.message_dict)

    def test_localized_name(self):
        brand = make_brand()
        with translation.override("fa"):
            self.assertEqual(brand.get_name(), BRAND_FA)
        with translation.override("en"):
            self.assertEqual(brand.get_name(), "Brand One")


class ProductModelTests(TestCase):
    def setUp(self):
        self.category = make_category()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(TEST_MEDIA_ROOT, ignore_errors=True)
        super().tearDownClass()

    def test_product_creation(self):
        product = make_product(category=self.category, brand=make_brand())
        self.assertEqual(product.name_fa, PRODUCT_FA)
        self.assertEqual(product.description_en, "English description")
        self.assertEqual(product.brand.slug, "brand-one")
        self.assertEqual(product.category, self.category)
        self.assertEqual(product.price, Decimal("1000.00"))
        self.assertTrue(product.is_active)
        self.assertIsNotNone(product.created_at)
        self.assertIsNotNone(product.updated_at)
        self.assertEqual(str(product), "Product One")

    def test_required_fields(self):
        product = Product(
            name_fa="",
            name_en="",
            slug="",
            description_fa="",
            description_en="",
            category=self.category,
        )
        with self.assertRaises(ValidationError) as error:
            product.full_clean()
        for field in ("name_fa", "name_en", "slug", "description_fa", "description_en"):
            self.assertIn(field, error.exception.message_dict)

    def test_category_required(self):
        product = Product(
            name_fa=PRODUCT_FA,
            name_en="No Category",
            slug="no-category",
            description_fa=DESCRIPTION_FA,
            description_en="Description",
            price=Decimal("100.00"),
        )
        with self.assertRaises(ValidationError) as error:
            product.full_clean()
        self.assertIn("category", error.exception.message_dict)

    def test_duplicate_slug(self):
        make_product(category=self.category)
        duplicate = Product(
            name_fa=PRODUCT_FA,
            name_en="Other",
            slug="product-one",
            description_fa=DESCRIPTION_FA,
            description_en="Description",
            category=self.category,
            price=Decimal("100.00"),
        )
        with self.assertRaises(ValidationError) as error:
            duplicate.full_clean()
        self.assertIn("slug", error.exception.message_dict)

    def test_price_validation(self):
        for invalid_price in (Decimal("0"), Decimal("-1.00")):
            product = Product(
                name_fa=PRODUCT_FA,
                name_en="Invalid Price",
                slug="invalid-price",
                description_fa=DESCRIPTION_FA,
                description_en="Description",
                category=self.category,
                price=invalid_price,
            )
            with self.assertRaises(ValidationError) as error:
                product.full_clean()
            self.assertIn("price", error.exception.message_dict)

    def test_discount_boundaries(self):
        for valid_discount in (0, 100):
            product = Product(
                name_fa=PRODUCT_FA,
                name_en="Valid Discount",
                slug="valid-discount-" + str(valid_discount),
                description_fa=DESCRIPTION_FA,
                description_en="Description",
                category=self.category,
                price=Decimal("100.00"),
                discount=valid_discount,
            )
            product.full_clean()
        for invalid_discount in (-1, 101):
            product = Product(
                name_fa=PRODUCT_FA,
                name_en="Invalid Discount",
                slug="invalid-discount-" + str(invalid_discount),
                description_fa=DESCRIPTION_FA,
                description_en="Description",
                category=self.category,
                price=Decimal("100.00"),
                discount=invalid_discount,
            )
            with self.assertRaises(ValidationError) as error:
                product.full_clean()
            self.assertIn("discount", error.exception.message_dict)

    def test_negative_stock_rejected(self):
        product = Product(
            name_fa=PRODUCT_FA,
            name_en="Negative Stock",
            slug="negative-stock",
            description_fa=DESCRIPTION_FA,
            description_en="Description",
            category=self.category,
            price=Decimal("100.00"),
            stock=-1,
        )
        with self.assertRaises(ValidationError) as error:
            product.full_clean()
        self.assertIn("stock", error.exception.message_dict)

    def test_database_constraints(self):
        product = make_product(category=self.category, discount=10)
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Product.objects.filter(pk=product.pk).update(discount=101)

    def test_discounted_price_calculation(self):
        product = make_product(category=self.category, price=Decimal("1000.00"), discount=25)
        self.assertEqual(product.discounted_price, Decimal("750.00"))
        product.discount = 0
        self.assertEqual(product.discounted_price, Decimal("1000.00"))
        product.price = Decimal("999.00")
        product.discount = 33
        self.assertEqual(product.discounted_price, Decimal("669.33"))

    def test_localized_content(self):
        product = make_product(category=self.category)
        with translation.override("fa"):
            self.assertEqual(product.get_name(), PRODUCT_FA)
            self.assertEqual(product.get_description(), DESCRIPTION_FA)
        with translation.override("en"):
            self.assertEqual(product.get_name(), "Product One")
            self.assertEqual(product.get_description(), "English description")

    def test_stock_availability(self):
        product = make_product(category=self.category, stock=3)
        self.assertTrue(product.is_in_stock)
        product.stock = 0
        self.assertFalse(product.is_in_stock)

    def test_image_configuration(self):
        image_field = Product._meta.get_field("image")
        self.assertEqual(image_field.upload_to, "products/")
        self.assertEqual(settings.MEDIA_URL, "/media/")
        self.assertTrue(str(settings.MEDIA_ROOT).endswith("media"))

    @override_settings(MEDIA_ROOT=TEST_MEDIA_ROOT)
    def test_valid_image_upload(self):
        data = {
            "name_fa": PRODUCT_FA,
            "name_en": "Image Product",
            "slug": "image-product",
            "description_fa": DESCRIPTION_FA,
            "description_en": "Description",
            "category": self.category.pk,
            "price": "100.00",
            "discount": 0,
            "stock": 1,
            "is_active": True,
            "image": make_image(),
        }
        form = ProductForm(data=data, files={"image": data["image"]})
        self.assertTrue(form.is_valid(), form.errors)
        product = form.save()
        self.assertTrue(product.image.name.startswith("products/"))
        self.assertTrue(product.image.url.startswith("/media/products/"))

    @override_settings(MEDIA_ROOT=TEST_MEDIA_ROOT)
    def test_invalid_image_extension(self):
        data = {
            "name_fa": PRODUCT_FA,
            "name_en": "Bad Image",
            "slug": "bad-image",
            "description_fa": DESCRIPTION_FA,
            "description_en": "Description",
            "category": self.category.pk,
            "price": "100.00",
            "image": SimpleUploadedFile("bad.txt", b"not an image", content_type="text/plain"),
        }
        form = ProductForm(data=data, files={"image": data["image"]})
        self.assertFalse(form.is_valid())
        self.assertIn("image", form.errors)


class ProductViewTests(TestCase):
    def setUp(self):
        self.category = make_category()
        self.brand = make_brand()
        self.active = make_product(
            category=self.category,
            brand=self.brand,
            slug="active-product",
            name_en="Active Product",
        )
        self.hidden = make_product(
            category=self.category,
            brand=self.brand,
            slug="hidden-product",
            name_en="Hidden Product",
            is_active=False,
        )

    def test_only_active_products_visible(self):
        response = self.client.get("/en/products/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Active Product")
        self.assertNotContains(response, "Hidden Product")
        self.assertEqual(list(response.context["products"]), [self.active])
        self.assertEqual(self.client.get("/en/products/hidden-product/").status_code, 404)

    def test_nonexistent_detail_returns_404(self):
        self.assertEqual(self.client.get("/en/products/missing-product/").status_code, 404)

    def test_category_filter(self):
        other_category = make_category(name_en="Category Two", slug="category-two")
        other_product = make_product(
            category=other_category,
            slug="other-product",
            name_en="Other Product",
        )
        response = self.client.get("/en/products/", {"category": "category-two"})
        self.assertEqual(list(response.context["products"]), [other_product])
        self.assertEqual(self.client.get("/en/products/", {"category": "missing"}).status_code, 200)

    def test_brand_filter(self):
        other_brand = make_brand(name_en="Brand Two", slug="brand-two")
        other_product = make_product(
            category=self.category,
            brand=other_brand,
            slug="branded-product",
            name_en="Branded Product",
        )
        response = self.client.get("/en/products/", {"brand": "brand-two"})
        self.assertEqual(list(response.context["products"]), [other_product])

    def test_search(self):
        response = self.client.get("/en/products/", {"q": "Active"})
        self.assertEqual(list(response.context["products"]), [self.active])
        empty = self.client.get("/en/products/", {"q": "no-matching-term"})
        self.assertContains(empty, "No products found.")

    def test_persian_list_and_detail(self):
        response = self.client.get("/products/")
        self.assertContains(response, PRODUCT_FA)
        detail = self.client.get("/products/active-product/")
        self.assertEqual(detail.status_code, 200)
        self.assertContains(detail, PRODUCT_FA)
        self.assertContains(detail, DESCRIPTION_FA)

    def test_english_list_and_detail(self):
        response = self.client.get("/en/products/")
        self.assertContains(response, "Active Product")
        detail = self.client.get("/en/products/active-product/")
        self.assertEqual(detail.status_code, 200)
        self.assertContains(detail, "Active Product")
        self.assertContains(detail, "English description")

    def test_price_display(self):
        product = make_product(
            category=self.category,
            slug="discounted-product",
            name_en="Discounted Product",
            price=Decimal("1000.00"),
            discount=25,
        )
        response = self.client.get("/en/products/discounted-product/")
        self.assertContains(response, "1000.00 Toman")
        self.assertContains(response, "750.00 Toman")
        self.assertEqual(product.discounted_price, Decimal("750.00"))


class ProductPaginationTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(
            name_fa="\u062f\u0633\u062a\u0647",
            name_en="Main Category",
            slug="main-category",
            description_fa="\u062a\u0648\u0636\u06cc\u062d",
            description_en="Description",
        )
        other_category = Category.objects.create(
            name_fa="\u062f\u0633\u062a\u0647",
            name_en="Other Category",
            slug="other-category",
            description_fa="\u062a\u0648\u0636\u06cc\u062d",
            description_en="Description",
        )
        self.brand = Brand.objects.create(
            name_fa="\u0628\u0631\u0646\u062f",
            name_en="Main Brand",
            slug="main-brand",
        )
        other_brand = Brand.objects.create(
            name_fa="\u0628\u0631\u0646\u062f",
            name_en="Other Brand",
            slug="other-brand",
        )
        for index in range(15):
            make_product(
                category=self.category,
                brand=self.brand,
                slug="alpha-" + str(index),
                name_en="Alpha Product " + str(index),
            )
        for index in range(3):
            make_product(
                category=other_category,
                brand=other_brand,
                slug="beta-" + str(index),
                name_en="Beta Product " + str(index),
            )

    def next_page_query(self, response):
        for value in re.findall(r'href="\?([^"]+)"', response.content.decode()):
            if "page=2" in value:
                return value.replace("&amp;", "&")
        self.fail("No next-page link found")

    def test_search_preserved_across_pages(self):
        response = self.client.get("/en/products/", {"q": "Alpha"})
        self.assertEqual(response.context["products"].paginator.num_pages, 2)
        query = self.next_page_query(response)
        self.assertEqual(parse_qs(query)["q"], ["Alpha"])
        second = self.client.get("/en/products/?" + query)
        self.assertEqual(second.context["products"].number, 2)
        self.assertEqual(len(second.context["products"].object_list), 3)

    def test_category_and_brand_filters_preserved(self):
        response = self.client.get(
            "/en/products/", {"category": "main-category", "brand": "main-brand"}
        )
        query = self.next_page_query(response)
        params = parse_qs(query)
        self.assertEqual(params["category"], ["main-category"])
        self.assertEqual(params["brand"], ["main-brand"])
        second = self.client.get("/en/products/?" + query)
        self.assertEqual(second.context["products"].number, 2)
        self.assertEqual(len(second.context["products"].object_list), 3)

    def test_combined_search_and_filters_preserved(self):
        data = {
            "q": "Alpha",
            "category": "main-category",
            "brand": "main-brand",
        }
        response = self.client.get("/en/products/", data)
        query = self.next_page_query(response)
        params = parse_qs(query)
        self.assertEqual(params["q"], ["Alpha"])
        self.assertEqual(params["category"], ["main-category"])
        self.assertEqual(params["brand"], ["main-brand"])
        second = self.client.get("/en/products/?" + query)
        self.assertEqual(second.context["products"].number, 2)
