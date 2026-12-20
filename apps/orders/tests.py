from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import translation

from apps.cart.utils import get_cart
from apps.categories.models import Category
from apps.products.models import Product

from .models import Order, OrderItem, OrderStatus, PaymentStatus

ORDERS_FA = "\u0633\u0641\u0627\u0631\u0634\u0627\u062a"
PRODUCT_FA = "\u0645\u062d\u0635\u0648\u0644 \u0633\u0641\u0627\u0631\u0634"
PRODUCT_FA_UPDATED = "\u0645\u062d\u0635\u0648\u0644 \u062c\u062f\u06cc\u062f"

ADDRESS = {
    "first_name": "Ava",
    "last_name": "Buyer",
    "phone": "5551234567",
    "province": "Tehran",
    "city": "Tehran",
    "full_address": "Test Street 1",
    "postal_code": "1234567890",
}


def en_url(name, *args):
    with translation.override("en"):
        return reverse(name, args=args)


def fa_url(name, *args):
    with translation.override("fa"):
        return reverse(name, args=args)


def name_in_fa(product):
    with translation.override("fa"):
        return product.get_name()


def make_user(username="buyer"):
    return get_user_model().objects.create_user(
        username=username,
        email=username + "@example.com",
        password="Str0ng!Pass123",
    )


def make_product(**kwargs):
    slug = kwargs.get("slug", "order-product")
    category = Category.objects.create(
        name_fa="\u062f\u0633\u062a\u0647",
        name_en="Order Category",
        slug="category-" + slug,
    )
    defaults = {
        "name_fa": PRODUCT_FA,
        "name_en": "Order Product",
        "slug": slug,
        "description_fa": "\u062a\u0648\u0636\u06cc\u062d\u0627\u062a",
        "description_en": "Description",
        "category": category,
        "price": Decimal("1000.00"),
        "discount": 25,
        "stock": 10,
    }
    defaults.update(kwargs)
    return Product.objects.create(**defaults)


def make_order(user, **kwargs):
    defaults = dict(ADDRESS)
    defaults.update(
        {
            "user": user,
            "subtotal": Decimal("750.00"),
            "total": Decimal("750.00"),
        }
    )
    defaults.update(kwargs)
    return Order.objects.create(**defaults)


class OrderModelTests(TestCase):
    def test_order_creation(self):
        order = make_order(make_user())
        self.assertEqual(order.status, OrderStatus.PENDING)
        self.assertEqual(order.payment_status, PaymentStatus.PENDING)
        self.assertTrue(order.order_number.startswith("SH-"))
        self.assertEqual(order.subtotal, Decimal("750.00"))
        self.assertEqual(str(order), order.order_number)
        self.assertIsNotNone(order.created_at)

    def test_order_number_unique(self):
        user = make_user()
        self.assertNotEqual(make_order(user).order_number, make_order(user).order_number)

    def test_order_item_snapshot_fields(self):
        product = make_product()
        order = make_order(make_user())
        item = OrderItem.objects.create(
            order=order,
            product=product,
            product_name=name_in_fa(product),
            unit_price=Decimal("750.00"),
            quantity=2,
            line_total=Decimal("1500.00"),
        )
        product.name_fa = PRODUCT_FA_UPDATED
        product.price = Decimal("9999.00")
        product.save()
        item.refresh_from_db()
        self.assertEqual(item.product_name, PRODUCT_FA)
        self.assertEqual(item.unit_price, Decimal("750.00"))
        self.assertEqual(item.line_total, Decimal("1500.00"))

    def test_order_item_survives_product_deletion(self):
        product = make_product()
        order = make_order(make_user())
        item = OrderItem.objects.create(
            order=order,
            product=product,
            product_name="Snapshot Name",
            unit_price=Decimal("100.00"),
            quantity=1,
            line_total=Decimal("100.00"),
        )
        product.delete()
        item.refresh_from_db()
        self.assertIsNone(item.product)
        self.assertEqual(item.product_name, "Snapshot Name")


class CheckoutTests(TestCase):
    def setUp(self):
        self.user = make_user()
        self.product = make_product()
        self.client.force_login(self.user)
        self.client.post(en_url("cart:add", self.product.id))

    def test_authenticated_checkout_page(self):
        response = self.client.get(en_url("orders:checkout"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Order Product")
        self.assertContains(response, "750.00 Toman")
        self.assertContains(response, "Shipping address")

    def test_anonymous_checkout_redirect(self):
        anonymous = Client()
        response = anonymous.get(en_url("orders:checkout"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(en_url("accounts:login"), response.url)
        self.assertIn("next=", response.url)

    def test_successful_checkout(self):
        response = self.client.post(en_url("orders:checkout"), ADDRESS)
        self.assertEqual(response.status_code, 302)
        order = Order.objects.get(user=self.user)
        self.assertRedirects(
            response,
            en_url("orders:detail", order.id),
            fetch_redirect_response=False,
        )
        self.assertEqual(order.first_name, "Ava")
        self.assertEqual(order.postal_code, "1234567890")
        self.assertEqual(order.subtotal, Decimal("750.00"))
        self.assertEqual(order.total, Decimal("750.00"))
        item = order.items.get()
        self.assertEqual(item.product_name, "Order Product")
        self.assertEqual(item.unit_price, Decimal("750.00"))
        self.assertEqual(item.quantity, 1)
        self.assertEqual(item.line_total, Decimal("750.00"))
        self.assertEqual(get_cart(self.client.session), {})

    def test_empty_cart_rejected(self):
        self.client.post(en_url("cart:clear"))
        response = self.client.get(en_url("orders:checkout"))
        self.assertRedirects(response, en_url("cart:detail"))
        self.assertEqual(Order.objects.count(), 0)

    def test_invalid_checkout_form(self):
        data = dict(ADDRESS)
        data.pop("phone")
        response = self.client.post(en_url("orders:checkout"), data)
        self.assertEqual(response.status_code, 200)
        self.assertIn("phone", response.context["form"].errors)
        self.assertEqual(Order.objects.count(), 0)
        self.assertEqual(get_cart(self.client.session), {self.product.id: 1})

    def test_multiple_items_and_totals(self):
        second = make_product(
            slug="second-product",
            name_en="Second Product",
            price=Decimal("500.00"),
            discount=10,
        )
        self.client.post(en_url("cart:add", second.id))
        self.client.post(en_url("orders:checkout"), ADDRESS)
        order = Order.objects.get(user=self.user)
        self.assertEqual(order.items.count(), 2)
        self.assertEqual(order.subtotal, Decimal("1200.00"))
        self.assertEqual(order.total, Decimal("1200.00"))
        prices = sorted(order.items.values_list("unit_price", flat=True))
        self.assertEqual(prices, [Decimal("450.00"), Decimal("750.00")])

    def test_inactive_product_rejected(self):
        self.product.is_active = False
        self.product.save()
        response = self.client.post(en_url("orders:checkout"), ADDRESS)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, en_url("cart:detail"))
        self.assertEqual(Order.objects.count(), 0)
        self.assertEqual(get_cart(self.client.session), {self.product.id: 1})

    def test_out_of_stock_product_rejected(self):
        self.product.stock = 0
        self.product.save()
        self.client.post(en_url("orders:checkout"), ADDRESS)
        self.assertEqual(Order.objects.count(), 0)

    def test_quantity_exceeding_stock_rejected(self):
        self.product.stock = 1
        self.product.save()
        session = self.client.session
        session["cart"] = {str(self.product.id): 5}
        session.save()
        self.client.post(en_url("orders:checkout"), ADDRESS)
        self.assertEqual(Order.objects.count(), 0)

    def test_deleted_product_rejected(self):
        self.product.delete()
        self.client.post(en_url("orders:checkout"), ADDRESS)
        self.assertEqual(Order.objects.count(), 0)

    def test_duplicate_order_prevention(self):
        self.client.post(en_url("orders:checkout"), ADDRESS)
        self.client.post(en_url("orders:checkout"), ADDRESS)
        self.assertEqual(Order.objects.count(), 1)


class PaymentTests(TestCase):
    def setUp(self):
        self.user = make_user()
        self.product = make_product(stock=5)
        self.client.force_login(self.user)
        self.client.post(en_url("cart:add", self.product.id))
        self.client.post(en_url("orders:checkout"), ADDRESS)
        self.order = Order.objects.get(user=self.user)

    def test_successful_payment(self):
        response = self.client.post(
            en_url("orders:payment", self.order.id, "success")
        )
        self.assertEqual(response.status_code, 302)
        self.order.refresh_from_db()
        self.product.refresh_from_db()
        self.assertEqual(self.order.payment_status, PaymentStatus.SUCCESS)
        self.assertEqual(self.order.status, OrderStatus.CONFIRMED)
        self.assertEqual(self.product.stock, 4)
        result = self.client.get(en_url("orders:payment_result", self.order.id))
        self.assertContains(result, "Payment successful. Your order is confirmed.")

    def test_failed_payment(self):
        self.client.post(en_url("orders:payment", self.order.id, "failed"))
        self.order.refresh_from_db()
        self.product.refresh_from_db()
        self.assertEqual(self.order.payment_status, PaymentStatus.FAILED)
        self.assertEqual(self.order.status, OrderStatus.PENDING)
        self.assertEqual(self.product.stock, 5)
        result = self.client.get(en_url("orders:payment_result", self.order.id))
        self.assertContains(result, "Payment failed. The order details remain available.")

    def test_repeated_payment_prevented(self):
        url = en_url("orders:payment", self.order.id, "success")
        self.client.post(url)
        self.client.post(url)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 4)
        result = self.client.get(en_url("orders:payment_result", self.order.id))
        self.assertContains(result, "This order has already been processed.")

    def test_insufficient_stock_at_payment(self):
        self.product.stock = 0
        self.product.save()
        self.client.post(en_url("orders:payment", self.order.id, "success"))
        self.order.refresh_from_db()
        self.product.refresh_from_db()
        self.assertEqual(self.order.payment_status, PaymentStatus.PENDING)
        self.assertEqual(self.product.stock, 0)

    def test_get_cannot_pay(self):
        response = self.client.get(en_url("orders:payment", self.order.id, "success"))
        self.assertEqual(response.status_code, 405)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 5)

    def test_payment_requires_csrf(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.user)
        response = client.post(en_url("orders:payment", self.order.id, "success"))
        self.assertEqual(response.status_code, 403)

    def test_other_user_cannot_pay(self):
        other = make_user("other")
        self.client.force_login(other)
        response = self.client.post(
            en_url("orders:payment", self.order.id, "success")
        )
        self.assertEqual(response.status_code, 404)

    def test_invalid_outcome(self):
        self.client.post(en_url("orders:payment", self.order.id, "bogus"))
        self.order.refresh_from_db()
        self.assertEqual(self.order.payment_status, PaymentStatus.PENDING)


class OrderAccessTests(TestCase):
    def setUp(self):
        self.user = make_user()
        self.other = make_user("other")

    def test_history_only_shows_own_orders(self):
        mine = make_order(self.user)
        theirs = make_order(self.other)
        self.client.force_login(self.user)
        response = self.client.get(en_url("orders:history"))
        self.assertContains(response, mine.order_number)
        self.assertNotContains(response, theirs.order_number)
        self.assertEqual(list(response.context["orders"]), [mine])

    def test_other_user_order_detail_returns_404(self):
        theirs = make_order(self.other)
        self.client.force_login(self.user)
        response = self.client.get(en_url("orders:detail", theirs.id))
        self.assertEqual(response.status_code, 404)

    def test_other_user_payment_result_returns_404(self):
        theirs = make_order(self.other)
        self.client.force_login(self.user)
        response = self.client.get(en_url("orders:payment_result", theirs.id))
        self.assertEqual(response.status_code, 404)

    def test_deleted_product_does_not_break_detail(self):
        product = make_product()
        order = make_order(self.user)
        OrderItem.objects.create(
            order=order,
            product=product,
            product_name="Historical Product",
            unit_price=Decimal("750.00"),
            quantity=1,
            line_total=Decimal("750.00"),
        )
        product.delete()
        self.client.force_login(self.user)
        response = self.client.get(en_url("orders:detail", order.id))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Historical Product")

    def test_product_changes_do_not_alter_snapshots(self):
        product = make_product()
        order = make_order(self.user)
        OrderItem.objects.create(
            order=order,
            product=product,
            product_name="Old Name",
            unit_price=Decimal("100.00"),
            quantity=1,
            line_total=Decimal("100.00"),
        )
        product.name_en = "New Name"
        product.price = Decimal("999.00")
        product.save()
        self.client.force_login(self.user)
        response = self.client.get(en_url("orders:detail", order.id))
        self.assertContains(response, "Old Name")
        self.assertNotContains(response, "New Name")

    def test_persian_and_english_rendering(self):
        order = make_order(self.user)
        self.client.force_login(self.user)
        fa = self.client.get(fa_url("orders:history"))
        self.assertContains(fa, ORDERS_FA)
        self.assertContains(fa, order.order_number)
        en = self.client.get(en_url("orders:history"))
        self.assertContains(en, "Order history")
        self.assertContains(en, order.order_number)

    def test_navigation_visibility(self):
        anonymous = self.client.get(en_url("products:list"))
        self.assertNotContains(anonymous, en_url("orders:history"))
        self.client.force_login(self.user)
        authenticated = self.client.get(en_url("products:list"))
        self.assertContains(authenticated, en_url("orders:history"))

    def test_cart_page_has_checkout_link(self):
        product = make_product()
        self.client.force_login(self.user)
        self.client.post(en_url("cart:add", product.id))
        response = self.client.get(en_url("cart:detail"))
        self.assertContains(response, en_url("orders:checkout"))
