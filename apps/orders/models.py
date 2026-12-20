import uuid

from django.conf import settings
from django.db import models
from django.db.models import Q
from django.utils.translation import gettext_lazy as _

from apps.products.models import Product


def generate_order_number():
    return "SH-" + uuid.uuid4().hex[:12].upper()


class OrderStatus(models.TextChoices):
    PENDING = "Pending", _("Pending")
    CONFIRMED = "Confirmed", _("Confirmed")
    SHIPPED = "Shipped", _("Shipped")
    DELIVERED = "Delivered", _("Delivered")
    CANCELLED = "Cancelled", _("Cancelled")


class PaymentStatus(models.TextChoices):
    PENDING = "Pending", _("Pending")
    SUCCESS = "Success", _("Success")
    FAILED = "Failed", _("Failed")


class Order(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name=_("User"),
        on_delete=models.CASCADE,
        related_name="orders",
    )
    order_number = models.CharField(
        _("Order number"),
        max_length=32,
        unique=True,
        default=generate_order_number,
    )
    first_name = models.CharField(_("First name"), max_length=100)
    last_name = models.CharField(_("Last name"), max_length=100)
    phone = models.CharField(_("Phone"), max_length=20)
    province = models.CharField(_("Province"), max_length=100)
    city = models.CharField(_("City"), max_length=100)
    full_address = models.TextField(_("Full address"))
    postal_code = models.CharField(_("Postal code"), max_length=20)
    subtotal = models.DecimalField(_("Subtotal"), max_digits=12, decimal_places=2)
    total = models.DecimalField(_("Total"), max_digits=12, decimal_places=2)
    status = models.CharField(
        _("Status"),
        max_length=20,
        choices=OrderStatus.choices,
        default=OrderStatus.PENDING,
    )
    payment_status = models.CharField(
        _("Payment status"),
        max_length=20,
        choices=PaymentStatus.choices,
        default=PaymentStatus.PENDING,
    )
    created_at = models.DateTimeField(_("Created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("Updated at"), auto_now=True)

    class Meta:
        verbose_name = _("Order")
        verbose_name_plural = _("Orders")
        ordering = ("-created_at",)
        constraints = [
            models.CheckConstraint(
                condition=Q(subtotal__gte=0) & Q(total__gte=0),
                name="order_amounts_nonnegative",
            )
        ]

    def __str__(self):
        return self.order_number


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order,
        verbose_name=_("Order"),
        on_delete=models.CASCADE,
        related_name="items",
    )
    product = models.ForeignKey(
        Product,
        verbose_name=_("Product"),
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
    )
    product_name = models.CharField(_("Product name"), max_length=200)
    unit_price = models.DecimalField(_("Unit price"), max_digits=12, decimal_places=2)
    quantity = models.PositiveIntegerField(_("Quantity"))
    line_total = models.DecimalField(_("Line total"), max_digits=12, decimal_places=2)

    class Meta:
        verbose_name = _("Order item")
        verbose_name_plural = _("Order items")
        constraints = [
            models.CheckConstraint(
                condition=Q(unit_price__gte=0) & Q(line_total__gte=0),
                name="orderitem_amounts_nonnegative",
            )
        ]

    def __str__(self):
        return self.product_name
