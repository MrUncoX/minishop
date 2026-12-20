from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext_lazy as _
from django.views.decorators.http import require_POST

from apps.products.models import Product

from .utils import (
    add_to_cart,
    clear_cart,
    get_cart_summary,
    remove_from_cart,
    update_cart,
)


def cart_detail(request):
    return render(request, "cart/cart_detail.html", get_cart_summary(request.session))


@require_POST
def cart_add(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if not product.is_active:
        messages.error(request, _("This product is not available."))
    elif product.stock <= 0:
        messages.error(request, _("This product is out of stock."))
    else:
        add_to_cart(request.session, product)
        messages.success(request, _("Product added to cart."))
    return redirect("cart:detail")


@require_POST
def cart_update(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if not product.is_active:
        remove_from_cart(request.session, product_id)
        messages.error(request, _("This product is not available."))
        return redirect("cart:detail")
    try:
        quantity = int(request.POST.get("quantity", ""))
    except (TypeError, ValueError):
        quantity = 0
    if quantity <= 0:
        messages.error(request, _("Quantity must be a positive number."))
    elif quantity > product.stock:
        update_cart(request.session, product, product.stock)
        messages.error(request, _("Quantity cannot exceed available stock."))
    else:
        update_cart(request.session, product, quantity)
        messages.success(request, _("Cart updated."))
    return redirect("cart:detail")


@require_POST
def cart_remove(request, product_id):
    remove_from_cart(request.session, product_id)
    messages.success(request, _("Product removed from cart."))
    return redirect("cart:detail")


@require_POST
def cart_clear(request):
    clear_cart(request.session)
    messages.success(request, _("Cart cleared."))
    return redirect("cart:detail")
