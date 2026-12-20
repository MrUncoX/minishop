from decimal import Decimal
from functools import wraps

from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Sum
from django.shortcuts import render

from apps.categories.models import Category
from apps.orders.models import Order, OrderStatus, PaymentStatus
from apps.products.models import Brand, Product


def staff_required(view_func):
    @login_required
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_staff:
            raise PermissionDenied
        return view_func(request, *args, **kwargs)

    return wrapper


@staff_required
def home(request):
    successful_orders = Order.objects.filter(payment_status=PaymentStatus.SUCCESS)
    total_sales = (
        successful_orders.aggregate(total=Sum("total"))["total"] or Decimal("0.00")
    )
    context = {
        "total_products": Product.objects.count(),
        "active_products": Product.objects.filter(is_active=True).count(),
        "total_categories": Category.objects.count(),
        "total_brands": Brand.objects.count(),
        "total_users": get_user_model().objects.count(),
        "total_orders": Order.objects.count(),
        "pending_orders": Order.objects.filter(status=OrderStatus.PENDING).count(),
        "successful_payments": successful_orders.count(),
        "total_sales": total_sales,
        "recent_orders": Order.objects.select_related("user")[:10],
    }
    return render(request, "dashboard/home.html", context)
