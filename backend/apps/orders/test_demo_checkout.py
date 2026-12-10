from decimal import Decimal

import pytest
from rest_framework.test import APIClient

from apps.cart.models import Cart, CartItem
from apps.orders.models import Order
from apps.products.models import Category, Product
from apps.users.models import User


@pytest.mark.django_db
def test_checkout_saves_demo_order_without_charging_or_changing_stock():
    customer = User.objects.create_user(
        email="demo-checkout@example.com",
        password="test-password-123",
        role="customer",
        status="approved",
    )
    seller = User.objects.create_user(
        email="demo-seller@example.com",
        password="test-password-123",
        role="seller",
        status="approved",
    )
    category = Category.objects.create(name="Demo Electronics")
    product = Product.objects.create(
        category=category,
        seller=seller,
        name="Demo Phone",
        sku="DEMO-PHONE-001",
        price=Decimal("250.00"),
        stock_quantity=7,
        is_active=True,
        is_deleted=False,
    )
    cart = Cart.objects.create(user=customer)
    CartItem.objects.create(cart=cart, product=product, quantity=2)

    client = APIClient()
    client.force_authenticate(user=customer)
    response = client.post(
        "/api/orders/",
        {
            "address": "12 Example Street, Cairo",
            "payment_method": "card_demo",
        },
        format="json",
    )

    assert response.status_code == 201
    order = Order.objects.get(pk=response.data["id"])
    assert order.is_demo is True
    assert order.payment_method == Order.PaymentMethod.CARD_DEMO
    assert order.total_price == Decimal("500.00")

    product.refresh_from_db()
    assert product.stock_quantity == 7
    assert not cart.items.exists()


@pytest.mark.django_db
def test_checkout_rejects_real_payment_method_values():
    customer = User.objects.create_user(
        email="invalid-payment@example.com",
        password="test-password-123",
        role="customer",
        status="approved",
    )
    seller = User.objects.create_user(
        email="invalid-payment-seller@example.com",
        password="test-password-123",
        role="seller",
        status="approved",
    )
    category = Category.objects.create(name="Demo Accessories")
    product = Product.objects.create(
        category=category,
        seller=seller,
        name="Demo Keyboard",
        sku="DEMO-KEYBOARD-001",
        price=Decimal("40.00"),
        stock_quantity=4,
        is_active=True,
        is_deleted=False,
    )
    cart = Cart.objects.create(user=customer)
    CartItem.objects.create(cart=cart, product=product, quantity=1)

    client = APIClient()
    client.force_authenticate(user=customer)
    response = client.post(
        "/api/orders/",
        {
            "address": "12 Example Street, Cairo",
            "payment_method": "stripe",
        },
        format="json",
    )

    assert response.status_code == 400
    assert not Order.objects.filter(user=customer).exists()
    product.refresh_from_db()
    assert product.stock_quantity == 4
