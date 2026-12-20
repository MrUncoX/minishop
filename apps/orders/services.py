from decimal import Decimal

from django.db import transaction
from django.utils.translation import gettext_lazy as _

from apps.cart.utils import clear_cart, get_cart
from apps.products.models import Product

from .models import Order, OrderItem, OrderStatus, PaymentStatus


def create_order_from_cart(user, data, session):
    cart = get_cart(session)
    if not cart:
        raise ValueError(_("Your cart is empty."))
    with transaction.atomic():
        products = {
            product.id: product
            for product in Product.objects.select_for_update().filter(
                id__in=cart.keys(), is_active=True
            )
        }
        items = []
        subtotal = Decimal("0.00")
        for product_id, quantity in cart.items():
            product = products.get(product_id)
            if product is None or product.stock < quantity:
                raise ValueError(_("Some products are no longer available."))
            unit_price = product.discounted_price
            line_total = unit_price * quantity
            subtotal += line_total
            items.append(
                OrderItem(
                    product=product,
                    product_name=product.get_name(),
                    unit_price=unit_price,
                    quantity=quantity,
                    line_total=line_total,
                )
            )
        order = Order.objects.create(
            user=user,
            first_name=data["first_name"],
            last_name=data["last_name"],
            phone=data["phone"],
            province=data["province"],
            city=data["city"],
            full_address=data["full_address"],
            postal_code=data["postal_code"],
            subtotal=subtotal,
            total=subtotal,
        )
        for item in items:
            item.order = order
        OrderItem.objects.bulk_create(items)
    clear_cart(session)
    return order


def process_payment(order, outcome):
    if order.payment_status != PaymentStatus.PENDING:
        return False, _("This order has already been processed.")
    if outcome == "success":
        with transaction.atomic():
            current = Order.objects.select_for_update().get(pk=order.pk)
            if current.payment_status != PaymentStatus.PENDING:
                return False, _("This order has already been processed.")
            reserved = []
            for item in current.items.select_related("product"):
                if item.product_id is None:
                    continue
                product = Product.objects.select_for_update().get(pk=item.product_id)
                if product.stock < item.quantity:
                    return False, _("Not enough stock to complete payment.")
                reserved.append((product, item.quantity))
            for product, quantity in reserved:
                product.stock -= quantity
                product.save(update_fields=["stock"])
            current.payment_status = PaymentStatus.SUCCESS
            current.status = OrderStatus.CONFIRMED
            current.save(update_fields=["payment_status", "status", "updated_at"])
        return True, _("Payment successful. Your order is confirmed.")
    if outcome == "failed":
        with transaction.atomic():
            current = Order.objects.select_for_update().get(pk=order.pk)
            if current.payment_status != PaymentStatus.PENDING:
                return False, _("This order has already been processed.")
            current.payment_status = PaymentStatus.FAILED
            current.save(update_fields=["payment_status", "updated_at"])
        return True, _("Payment failed. The order details remain available.")
    return False, _("Invalid payment outcome.")
