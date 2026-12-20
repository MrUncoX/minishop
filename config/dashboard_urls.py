from django.urls import path

from . import dashboard
from apps.accounts import dashboard_views as accounts_views
from apps.categories import dashboard_views as categories_views
from apps.orders import dashboard_views as orders_views
from apps.products import dashboard_views as products_views

app_name = "dashboard"

urlpatterns = [
    path("", dashboard.home, name="home"),
    path("products/", products_views.product_list, name="product_list"),
    path("products/create/", products_views.product_form, name="product_create"),
    path("products/<int:pk>/edit/", products_views.product_form, name="product_edit"),
    path("products/<int:pk>/toggle/", products_views.product_toggle, name="product_toggle"),
    path(
        "products/<int:pk>/image/remove/",
        products_views.product_image_remove,
        name="product_image_remove",
    ),
    path("brands/", products_views.brand_list, name="brand_list"),
    path("brands/create/", products_views.brand_form, name="brand_create"),
    path("brands/<int:pk>/edit/", products_views.brand_form, name="brand_edit"),
    path("brands/<int:pk>/toggle/", products_views.brand_toggle, name="brand_toggle"),
    path("categories/", categories_views.category_list, name="category_list"),
    path("categories/create/", categories_views.category_form, name="category_create"),
    path("categories/<int:pk>/edit/", categories_views.category_form, name="category_edit"),
    path("categories/<int:pk>/toggle/", categories_views.category_toggle, name="category_toggle"),
    path("users/", accounts_views.user_list, name="user_list"),
    path("users/<int:pk>/toggle/", accounts_views.user_toggle, name="user_toggle"),
    path("orders/", orders_views.order_list, name="order_list"),
    path("orders/<int:pk>/", orders_views.order_detail, name="order_detail"),
    path("orders/<int:pk>/status/", orders_views.order_status, name="order_status"),
    path("reports/", orders_views.report, name="report"),
]
