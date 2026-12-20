from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext_lazy as _
from django.views.decorators.http import require_POST

from apps.cart.utils import get_cart_summary

from .forms import CheckoutForm
from .models import Order
from .services import create_order_from_cart, process_payment


@login_required
def checkout(request):
    summary = get_cart_summary(request.session)
    if not summary["items"]:
        messages.error(request, _("Your cart is empty."))
        return redirect("cart:detail")
    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            try:
                order = create_order_from_cart(
                    request.user, form.cleaned_data, request.session
                )
            except ValueError as error:
                messages.error(request, str(error))
                return redirect("cart:detail")
            messages.success(
                request, _("Order created. Please complete the simulated payment.")
            )
            return redirect("orders:detail", order_id=order.id)
    else:
        form = CheckoutForm()
    return render(
        request,
        "orders/checkout.html",
        {"form": form, "summary": summary},
    )


@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user)
    return render(request, "orders/order_history.html", {"orders": orders})


@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, "orders/order_detail.html", {"order": order})


@login_required
@require_POST
def payment(request, order_id, outcome):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    success, message = process_payment(order, outcome)
    if success and outcome == "success":
        messages.success(request, message)
    else:
        messages.error(request, message)
    return redirect("orders:payment_result", order_id=order.id)


@login_required
def payment_result(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, "orders/payment_result.html", {"order": order})
