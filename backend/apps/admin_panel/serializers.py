from rest_framework import serializers

from apps.orders.models import Order
from apps.orders.serializers import OrderItemSerializer

from .models import Banner


class AdminUserSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    first_name = serializers.CharField(read_only=True)
    last_name = serializers.CharField(read_only=True)
    email = serializers.EmailField(read_only=True)
    role = serializers.CharField(read_only=True)
    is_active = serializers.BooleanField(read_only=True)
    status = serializers.CharField(read_only=True)
    is_deleted = serializers.BooleanField(read_only=True)

    def to_representation(self, instance):
        full_name = (
            f"{instance.first_name} {instance.last_name}".strip()
            or instance.email
        )

        return {
            "id": instance.pk,
            "name": full_name,
            "first_name": instance.first_name,
            "last_name": instance.last_name,
            "email": instance.email,
            "role": instance.role,
            "is_active": instance.is_active,
            "status": instance.status,
            "is_deleted": instance.is_deleted,
            "created_at": instance.date_joined.isoformat(),
        }


class AdminUserUpdateSerializer(serializers.Serializer):

    is_active = serializers.BooleanField(
        required=False
    )

    role = serializers.ChoiceField(
        choices=[
            "customer",
            "seller",
            "admin"
        ],
        required=False
    )

    status = serializers.ChoiceField(
        choices=[
            "pending",
            "approved",
            "restricted"
        ],
        required=False
    )

    def validate(self, attrs):
        if not attrs:
            raise serializers.ValidationError(
                "Provide at least one field to update."
            )

        return attrs
    

class AdminUpdateStatusSerializer(serializers.Serializer):

    status = serializers.ChoiceField(
        choices=Order.Status.choices,
        required=True
    )

class AdminProductUpdateSerializer(serializers.Serializer):
    name = serializers.CharField(required=False)
    description = serializers.CharField(required=False)
    price = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        required=False
    )
    stock_quantity = serializers.IntegerField(
        required=False
    )
    is_active = serializers.BooleanField(
        required=False
    )
    category = serializers.IntegerField(
        required=False
    )

    def validate(self, attrs):
        if not attrs:
            raise serializers.ValidationError(
                "Provide at least one field."
            )
        return attrs
class AdminOrderItemSerializer(OrderItemSerializer):
    product_id = serializers.IntegerField(read_only=True)
    subtotal = serializers.SerializerMethodField()

    class Meta(OrderItemSerializer.Meta):
        fields = [
            "id",
            "product",
            "product_id",
            "product_name",
            "quantity",
            "price",
            "total",
            "subtotal",
        ]

    def get_subtotal(self, obj):
        return obj.get_total()


class AdminOrderSerializer(serializers.ModelSerializer):
    """Order representation used by the Angular admin panel."""

    items = AdminOrderItemSerializer(many=True, read_only=True)
    customer_id = serializers.IntegerField(source="user_id", read_only=True)
    customer_name = serializers.SerializerMethodField()
    customer_email = serializers.CharField(source="user.email", read_only=True)
    total_amount = serializers.DecimalField(
        source="total_price",
        max_digits=10,
        decimal_places=2,
        read_only=True,
    )
    payment_method = serializers.SerializerMethodField()
    shipping_address = serializers.CharField(source="address", read_only=True)

    class Meta:
        model = Order
        fields = [
            "id",
            "customer_id",
            "customer_name",
            "customer_email",
            "total_amount",
            "total_price",
            "status",
            "payment_method",
            "shipping_address",
            "address",
            "items",
            "created_at",
            "updated_at",
        ]

    def get_customer_name(self, obj):
        user = obj.user
        return (
            f"{user.first_name} {user.last_name}".strip()
            or getattr(user, "email", str(user))
        )

    def get_payment_method(self, obj):
        return "Cash on Delivery"


class BannerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Banner
        fields = "__all__"