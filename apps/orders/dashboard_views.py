from decimal import Decimal

from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Count, Q, Sum
from django.db.models.functions import TruncDay
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext_lazy as _
from django.views.decorators.http import require_POST

from config.dashboard import staff_required

from .dashboard_forms import OrderStatusForm
from .models import Order, OrderItem, OrderStatus, PaymentStatus


@staff_required
def order_list(request):
    orders = Order.objects.select_related("user")
    query = request.GET.get("q", "").strip()
    status = request.GET.get("status", "")
    payment_status = request.GET.get("payment_status", "")
    if query:
        orders = orders.filter(
            Q(order_number__icontains=query)
            | Q(user__username__icontains=query)
            | Q(first_name__icontains=query)
            | Q(last_name__icontains=query)
        )
    if status in [choice[0] for choice in OrderStatus.choices]:
        orders = orders.filter(status=status)
    if payment_status in [choice[0] for choice in PaymentStatus.choices]:
        orders = orders.filter(payment_status=payment_status)
    paginator = Paginator(orders, 10)
    return render(
        request,
        "orders/dashboard/order_list.html",
        {
            "orders": paginator.get_page(request.GET.get("page")),
            "query": query,
            "status": status,
            "payment_status": payment_status,
            "status_choices": OrderStatus.choices,
            "payment_choices": PaymentStatus.choices,
        },
    )


@staff_required
def order_detail(request, pk):
    order = get_object_or_404(
        Order.objects.select_related("user").prefetch_related("items"), pk=pk
    )
    return render(
        request,
        "orders/dashboard/order_detail.html",
        {"order": order, "status_form": OrderStatusForm()},
    )


@staff_required
@require_POST
def order_status(request, pk):
    order = get_object_or_404(Order, pk=pk)
    form = OrderStatusForm(request.POST)
    if form.is_valid():
        order.status = form.cleaned_data["status"]
        order.save(update_fields=["status", "updated_at"])
        messages.success(request, _("Order status changed."))
    else:
        messages.error(request, _("Invalid order status."))
    return redirect("dashboard:order_detail", pk=pk)


@staff_required
def report(request):
    successful_orders = Order.objects.filter(payment_status=PaymentStatus.SUCCESS)
    daily = (
        successful_orders.annotate(day=TruncDay("created_at"))
        .values("day")
        .annotate(count=Count("id"), total=Sum("total"))
        .order_by("day")
    )
    best_sellers = (
        OrderItem.objects.filter(order__payment_status=PaymentStatus.SUCCESS)
        .values("product_name")
        .annotate(quantity=Sum("quantity"), revenue=Sum("line_total"))
        .order_by("-quantity")[:10]
    )
    return render(
        request,
        "orders/dashboard/report.html",
        {
            "total_orders": Order.objects.count(),
            "successful_count": successful_orders.count(),
            "total_sales": successful_orders.aggregate(total=Sum("total"))["total"]
            or Decimal("0.00"),
            "daily": daily,
            "best_sellers": best_sellers,
        },
    )
