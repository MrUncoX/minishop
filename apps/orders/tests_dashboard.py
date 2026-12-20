from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import translation

from apps.orders.models import Order, OrderItem, OrderStatus, PaymentStatus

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
        return reverse("dashboard:" + name, args=args)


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


def make_item(order, **kwargs):
    defaults = {
        "order": order,
        "product_name": "Snapshot Product",
        "unit_price": Decimal("750.00"),
        "quantity": 1,
        "line_total": Decimal("750.00"),
    }
    defaults.update(kwargs)
    return OrderItem.objects.create(**defaults)


class DashboardOrderTests(TestCase):
    def setUp(self):
        self.staff = get_user_model().objects.create_user(
            username="manager",
            email="manager@example.com",
            password="Str0ng!Pass123",
            is_staff=True,
        )
        self.customer = get_user_model().objects.create_user(
            username="customer",
            email="customer@example.com",
            password="Str0ng!Pass123",
        )
        self.client.force_login(self.staff)
        self.order = make_order(self.customer)
        make_item(self.order)

    def test_order_list_search_and_filters(self):
        make_order(self.customer, status=OrderStatus.SHIPPED)
        response = self.client.get(en_url("order_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.order.order_number)
        searched = self.client.get(en_url("order_list"), {"q": "customer"})
        self.assertContains(searched, self.order.order_number)
        filtered = self.client.get(
            en_url("order_list"),
            {"status": "Pending", "payment_status": "Pending"},
        )
        self.assertEqual(list(filtered.context["orders"]), [self.order])

    def test_order_detail_uses_snapshots(self):
        response = self.client.get(en_url("order_detail", self.order.pk))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Snapshot Product")
        self.assertContains(response, "750.00 Toman")

    def test_valid_status_update(self):
        response = self.client.post(
            en_url("order_status", self.order.pk), {"status": "Shipped"}
        )
        self.assertEqual(response.status_code, 302)
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, OrderStatus.SHIPPED)

    def test_invalid_status_rejected(self):
        self.client.post(
            en_url("order_status", self.order.pk), {"status": "Paid"}
        )
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, OrderStatus.PENDING)

    def test_payment_status_cannot_be_changed(self):
        self.client.post(
            en_url("order_status", self.order.pk),
            {"status": "Delivered", "payment_status": "Success"},
        )
        self.order.refresh_from_db()
        self.assertEqual(self.order.payment_status, PaymentStatus.PENDING)
        self.assertEqual(self.order.status, OrderStatus.DELIVERED)

    def test_snapshots_unchanged_after_status_update(self):
        item = self.order.items.get()
        self.client.post(
            en_url("order_status", self.order.pk), {"status": "Cancelled"}
        )
        item.refresh_from_db()
        self.assertEqual(item.product_name, "Snapshot Product")
        self.assertEqual(item.unit_price, Decimal("750.00"))


class DashboardReportTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(
            username="manager",
            email="manager@example.com",
            password="Str0ng!Pass123",
            is_staff=True,
        )
        self.client.force_login(user)
        customer = get_user_model().objects.create_user(
            username="buyer",
            email="buyer@example.com",
            password="Str0ng!Pass123",
        )
        self.success = make_order(
            customer, payment_status=PaymentStatus.SUCCESS, total=Decimal("750.00")
        )
        make_item(self.success, quantity=2, line_total=Decimal("1500.00"))
        make_order(customer, payment_status=PaymentStatus.FAILED)
        make_order(customer, payment_status=PaymentStatus.PENDING)

    def test_report_totals_and_exclusions(self):
        response = self.client.get(en_url("report"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["total_orders"], 3)
        self.assertEqual(response.context["successful_count"], 1)
        self.assertEqual(response.context["total_sales"], Decimal("750.00"))
        self.assertContains(response, "Total sales")

    def test_daily_aggregation(self):
        response = self.client.get(en_url("report"))
        self.assertEqual(len(response.context["daily"]), 1)
        self.assertEqual(response.context["daily"][0]["count"], 1)

    def test_best_sellers(self):
        response = self.client.get(en_url("report"))
        self.assertEqual(len(response.context["best_sellers"]), 1)
        self.assertEqual(response.context["best_sellers"][0]["product_name"], "Snapshot Product")
        self.assertEqual(response.context["best_sellers"][0]["quantity"], 2)
