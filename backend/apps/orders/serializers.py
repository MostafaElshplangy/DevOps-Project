from decimal import Decimal

from django.db import transaction
from rest_framework import serializers

from apps.cart.models import Cart

from .models import Order, OrderItem


def _get_product_price(product):
    for attribute_name in ("price", "current_price", "sale_price"):
        price_value = getattr(product, attribute_name, None)
        if price_value is not None:
            return Decimal(str(price_value))
    raise serializers.ValidationError("Product price is not available.")


class OrderItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name", read_only=True)
    total = serializers.SerializerMethodField()

    class Meta:
        model = OrderItem
        fields = ["id", "product", "product_name", "quantity", "price", "total"]
        read_only_fields = ["price"]

    def get_total(self, obj):
        return obj.get_total()


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    user = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Order
        fields = [
            "id", "user", "status", "total_price", "address", "payment_method",
            "is_demo", "items", "created_at",
        ]
        read_only_fields = ["user", "status", "total_price", "is_demo"]


class CreateOrderSerializer(serializers.ModelSerializer):
    payment_method = serializers.ChoiceField(
        choices=Order.PaymentMethod.choices,
        default=Order.PaymentMethod.CASH_ON_DELIVERY,
    )

    class Meta:
        model = Order
        fields = ["address", "payment_method"]

    def create(self, validated_data):
        request = self.context["request"]
        cart, _ = Cart.objects.get_or_create(user=request.user)
        cart_items = list(cart.items.select_related("product"))

        if not cart_items:
            raise serializers.ValidationError("Your cart is empty.")

        # This is a demo checkout: persist the customer's intent only.
        # Never charge a payment method, reserve stock, or decrement inventory.
        with transaction.atomic():
            order = Order.objects.create(
                user=request.user,
                address=validated_data["address"],
                payment_method=validated_data["payment_method"],
                is_demo=True,
                status=Order.Status.PENDING,
            )
            total_price = Decimal("0.00")

            for cart_item in cart_items:
                product = cart_item.product
                unit_price = _get_product_price(product)
                total_price += unit_price * cart_item.quantity
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=cart_item.quantity,
                    price=unit_price,
                )

            order.total_price = total_price
            order.save(update_fields=["total_price"])
            cart.items.all().delete()

        return order
