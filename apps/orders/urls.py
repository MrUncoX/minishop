from django.urls import path

from . import views

app_name = "orders"

urlpatterns = [
    path("", views.order_history, name="history"),
    path("checkout/", views.checkout, name="checkout"),
    path("<int:order_id>/", views.order_detail, name="detail"),
    path("<int:order_id>/pay/<str:outcome>/", views.payment, name="payment"),
    path("<int:order_id>/result/", views.payment_result, name="payment_result"),
]
