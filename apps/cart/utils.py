from decimal import Decimal

from apps.products.models import Product

CART_SESSION_KEY = "cart"


def get_cart(session):
    raw_cart = session.get(CART_SESSION_KEY, {})
    if not isinstance(raw_cart, dict):
        return {}
    cart = {}
    for product_id, quantity in raw_cart.items():
        try:
            product_id = int(product_id)
            quantity = int(quantity)
        except (TypeError, ValueError):
            continue
        if quantity > 0:
            cart[product_id] = quantity
    return cart


def save_cart(session, cart):
    session[CART_SESSION_KEY] = {
        str(product_id): quantity for product_id, quantity in cart.items()
    }
    session.modified = True


def get_cart_count(session):
    return sum(get_cart(session).values())


def get_cart_summary(session):
    cart = get_cart(session)
    products = {
        product.id: product
        for product in Product.objects.filter(id__in=cart.keys(), is_active=True)
    }
    items = []
    subtotal = Decimal("0.00")
    adjusted = False
    for product_id, quantity in cart.items():
        product = products.get(product_id)
        if product is None or product.stock <= 0:
            adjusted = True
            continue
        if quantity > product.stock:
            quantity = product.stock
            adjusted = True
        unit_price = product.discounted_price
        line_total = unit_price * quantity
        items.append(
            {
                "product": product,
                "quantity": quantity,
                "unit_price": unit_price,
                "line_total": line_total,
            }
        )
        subtotal += line_total
    return {
        "items": items,
        "subtotal": subtotal,
        "total": subtotal,
        "count": get_cart_count(session),
        "adjusted": adjusted,
    }


def add_to_cart(session, product):
    cart = get_cart(session)
    quantity = cart.get(product.id, 0) + 1
    cart[product.id] = min(quantity, product.stock)
    save_cart(session, cart)


def update_cart(session, product, quantity):
    cart = get_cart(session)
    cart[product.id] = min(quantity, product.stock)
    save_cart(session, cart)


def remove_from_cart(session, product_id):
    cart = get_cart(session)
    cart.pop(product_id, None)
    save_cart(session, cart)


def clear_cart(session):
    session.pop(CART_SESSION_KEY, None)
    session.modified = True
