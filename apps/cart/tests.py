from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import translation

from apps.categories.models import Category
from apps.products.models import Product

from .utils import get_cart

CATEGORY_FA = "\u062f\u0633\u062a\u0647 \u0633\u0628\u062f"
PRODUCT_FA = "\u0645\u062d\u0635\u0648\u0644 \u0633\u0628\u062f"
DESCRIPTION_FA = "\u062a\u0648\u0636\u06cc\u062d\u0627\u062a \u0633\u0628\u062f"
CART_FA = "\u0633\u0628\u062f \u062e\u0631\u06cc\u062f"


def make_product(**kwargs):
    slug = kwargs.get("slug", "cart-product")
    category = Category.objects.create(
        name_fa=CATEGORY_FA,
        name_en="Cart Category",
        slug="category-" + slug,
    )
    defaults = {
        "name_fa": PRODUCT_FA,
        "name_en": "Cart Product",
        "slug": slug,
        "description_fa": DESCRIPTION_FA,
        "description_en": "Cart description",
        "category": category,
        "price": Decimal("1000.00"),
        "discount": 0,
        "stock": 5,
        "is_active": True,
    }
    defaults.update(kwargs)
    return Product.objects.create(**defaults)


def en_url(name, *args):
    with translation.override("en"):
        return reverse("cart:" + name, args=args)


class CartViewTests(TestCase):
    def setUp(self):
        self.product = make_product(
            slug="cart-product",
            name_en="Cart Product",
            price=Decimal("1000.00"),
            discount=25,
            stock=5,
        )

    def test_empty_cart_display(self):
        response = self.client.get("/en/cart/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Your cart is empty.")
        self.assertEqual(list(response.context["items"]), [])
        self.assertEqual(response.context["subtotal"], Decimal("0.00"))
        self.assertEqual(response.context["total"], Decimal("0.00"))

    def test_add_active_product(self):
        response = self.client.post(en_url("add", self.product.id))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, en_url("detail"))
        self.assertEqual(get_cart(self.client.session), {self.product.id: 1})
        self.assertContains(self.client.get("/en/cart/"), "Product added to cart.")

    def test_adding_twice_increases_quantity(self):
        url = en_url("add", self.product.id)
        self.client.post(url)
        self.client.post(url)
        self.assertEqual(get_cart(self.client.session), {self.product.id: 2})

    def test_reject_inactive_product(self):
        self.product.is_active = False
        self.product.save()
        self.client.post(en_url("add", self.product.id))
        self.assertEqual(get_cart(self.client.session), {})
        self.assertContains(self.client.get("/en/cart/"), "This product is not available.")

    def test_reject_out_of_stock_product(self):
        self.product.stock = 0
        self.product.save()
        self.client.post(en_url("add", self.product.id))
        self.assertEqual(get_cart(self.client.session), {})
        self.assertContains(self.client.get("/en/cart/"), "This product is out of stock.")

    def test_update_quantity(self):
        self.client.post(en_url("add", self.product.id))
        response = self.client.post(
            en_url("update", self.product.id),
            {"quantity": "3"},
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(get_cart(self.client.session), {self.product.id: 3})
        self.assertContains(self.client.get("/en/cart/"), "Cart updated.")

    def test_reject_zero_quantity(self):
        self.client.post(en_url("add", self.product.id))
        self.client.post(en_url("update", self.product.id), {"quantity": "0"})
        self.assertEqual(get_cart(self.client.session), {self.product.id: 1})
        self.assertContains(self.client.get("/en/cart/"), "Quantity must be a positive number.")

    def test_reject_negative_quantity(self):
        self.client.post(en_url("add", self.product.id))
        self.client.post(en_url("update", self.product.id), {"quantity": "-2"})
        self.assertEqual(get_cart(self.client.session), {self.product.id: 1})

    def test_reject_non_integer_quantity(self):
        self.client.post(en_url("add", self.product.id))
        self.client.post(en_url("update", self.product.id), {"quantity": "abc"})
        self.assertEqual(get_cart(self.client.session), {self.product.id: 1})

    def test_quantity_cannot_exceed_stock(self):
        self.client.post(en_url("add", self.product.id))
        self.client.post(en_url("update", self.product.id), {"quantity": "99"})
        self.assertEqual(get_cart(self.client.session), {self.product.id: 5})
        self.assertContains(self.client.get("/en/cart/"), "Quantity cannot exceed available stock.")

    def test_remove_item(self):
        self.client.post(en_url("add", self.product.id))
        response = self.client.post(en_url("remove", self.product.id))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(get_cart(self.client.session), {})
        self.assertContains(self.client.get("/en/cart/"), "Product removed from cart.")

    def test_clear_cart(self):
        other = make_product(slug="other-product", name_en="Other Product")
        self.client.post(en_url("add", self.product.id))
        self.client.post(reverse("cart:add", args=[other.id]))
        self.assertEqual(len(get_cart(self.client.session)), 2)
        response = self.client.post(en_url("clear"))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(get_cart(self.client.session), {})
        self.assertContains(self.client.get("/en/cart/"), "Cart cleared.")

    def test_anonymous_user_can_use_cart(self):
        self.assertFalse("_auth_user_id" in self.client.session)
        self.client.post(en_url("add", self.product.id))
        self.assertEqual(get_cart(self.client.session), {self.product.id: 1})

    def test_authenticated_user_can_use_cart(self):
        user = get_user_model().objects.create_user(
            username="cartuser",
            email="cart@example.com",
            password="Str0ng!Pass123",
        )
        self.client.force_login(user)
        self.client.post(en_url("add", self.product.id))
        self.assertEqual(get_cart(self.client.session), {self.product.id: 1})
        self.assertEqual(self.client.get("/en/cart/").status_code, 200)

    def test_discounted_price_and_totals(self):
        url = en_url("add", self.product.id)
        self.client.post(url)
        self.client.post(url)
        response = self.client.get("/en/cart/")
        item = response.context["items"][0]
        self.assertEqual(item["unit_price"], Decimal("750.00"))
        self.assertEqual(item["line_total"], Decimal("1500.00"))
        self.assertEqual(response.context["subtotal"], Decimal("1500.00"))
        self.assertEqual(response.context["total"], Decimal("1500.00"))
        self.assertContains(response, "750.00 Toman")
        self.assertContains(response, "1500.00 Toman")

    def test_deleted_product_is_handled(self):
        self.client.post(en_url("add", self.product.id))
        self.product.delete()
        response = self.client.get("/en/cart/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context["items"]), [])
        self.assertTrue(response.context["adjusted"])
        self.assertContains(response, "Some items were adjusted or removed")

    def test_inactive_product_after_addition(self):
        self.client.post(en_url("add", self.product.id))
        self.product.is_active = False
        self.product.save()
        response = self.client.get("/en/cart/")
        self.assertEqual(list(response.context["items"]), [])
        self.assertTrue(response.context["adjusted"])

    def test_out_of_stock_product_after_addition(self):
        self.client.post(en_url("add", self.product.id))
        self.product.stock = 0
        self.product.save()
        response = self.client.get("/en/cart/")
        self.assertEqual(list(response.context["items"]), [])
        self.assertTrue(response.context["adjusted"])

    def test_reduced_stock_clamps_quantity(self):
        url = en_url("add", self.product.id)
        self.client.post(url)
        self.client.post(url)
        self.client.post(url)
        self.product.stock = 2
        self.product.save()
        response = self.client.get("/en/cart/")
        self.assertEqual(response.context["items"][0]["quantity"], 2)
        self.assertTrue(response.context["adjusted"])

    def test_get_requests_cannot_modify_cart(self):
        for name in ("add", "update", "remove"):
            response = self.client.get(reverse("cart:" + name, args=[self.product.id]))
            self.assertEqual(response.status_code, 405)
        self.assertEqual(self.client.get(en_url("clear")).status_code, 405)
        self.assertEqual(get_cart(self.client.session), {})

    def test_post_requires_csrf(self):
        client = Client(enforce_csrf_checks=True)
        response = client.post(en_url("add", self.product.id))
        self.assertEqual(response.status_code, 403)
        self.assertEqual(get_cart(client.session), {})

    def test_malformed_session_data(self):
        session = self.client.session
        session["cart"] = "broken"
        session.save()
        self.assertEqual(self.client.get("/en/cart/").status_code, 200)
        self.assertEqual(list(self.client.get("/en/cart/").context["items"]), [])
        session = self.client.session
        session["cart"] = {"abc": "x", "1": None, "-2": 3}
        session.save()
        self.assertEqual(self.client.get("/en/cart/").status_code, 200)

    def test_persian_and_english_rendering(self):
        self.client.post(en_url("add", self.product.id))
        fa = self.client.get("/cart/")
        self.assertContains(fa, PRODUCT_FA)
        self.assertContains(fa, CART_FA)
        en = self.client.get("/en/cart/")
        self.assertContains(en, "Cart Product")
        self.assertContains(en, "Cart")

    def test_cart_count_in_navigation(self):
        page = self.client.get("/en/products/")
        self.assertContains(page, '<span class="badge bg-light text-navy">0</span>')
        self.client.post(en_url("add", self.product.id))
        page = self.client.get("/en/products/")
        self.assertEqual(page.context["cart_count"], 1)
        self.assertContains(page, '<span class="badge bg-light text-navy">1</span>')

    def test_add_to_cart_form_present_on_product_pages(self):
        listing = self.client.get("/en/products/")
        self.assertContains(listing, en_url("add", self.product.id))
        detail = self.client.get("/en/products/" + self.product.slug + "/")
        self.assertContains(detail, en_url("add", self.product.id))
