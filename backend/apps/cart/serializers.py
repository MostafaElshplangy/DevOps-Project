from rest_framework import serializers

from apps.products.models import Product
from apps.products.serializers import ProductImageSerializer

from .models import Cart, CartItem


class CartProductSerializer(serializers.ModelSerializer):
    """Compact product representation embedded in cart items."""

    primary_image = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = ["id", "name", "slug", "price", "stock_quantity", "primary_image"]

    def get_primary_image(self, obj):
        images = list(obj.images.all())
        primary = next((image for image in images if image.is_primary), None)
        if primary is None and images:
            primary = images[0]
        if primary is None:
            return None
        return ProductImageSerializer(primary, context=self.context).data


class CartItemSerializer(serializers.ModelSerializer):
    product = CartProductSerializer(read_only=True)
    product_name = serializers.CharField(source="product.name", read_only=True)
    product_price = serializers.DecimalField(
        source="product.price",
        max_digits=10,
        decimal_places=2,
        read_only=True,
    )
    line_subtotal = serializers.SerializerMethodField()
    total = serializers.SerializerMethodField()

    class Meta:
        model = CartItem
        fields = [
            "id",
            "product",
            "product_name",
            "product_price",
            "quantity",
            "line_subtotal",
            "total",
        ]

    def get_line_subtotal(self, obj):
        return float(obj.quantity * obj.product.price)

    def get_total(self, obj):
        # Backwards-compatible alias used by older clients.
        return float(obj.quantity * obj.product.price)


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    subtotal = serializers.SerializerMethodField()
    tax = serializers.SerializerMethodField()
    shipping = serializers.SerializerMethodField()
    total = serializers.SerializerMethodField()
    total_price = serializers.SerializerMethodField()
    total_items = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields = [
            "id",
            "user",
            "session_key",
            "items",
            "subtotal",
            "tax",
            "shipping",
            "total",
            "total_price",
            "total_items",
            "coupon_code",
            "created_at",
            "updated_at",
        ]

    def _totals(self, obj):
        from .services import CartService

        if not hasattr(self, "_totals_cache"):
            self._totals_cache = {}
        if obj.pk not in self._totals_cache:
            self._totals_cache[obj.pk] = CartService.calculate_totals(obj)
        return self._totals_cache[obj.pk]

    def get_subtotal(self, obj):
        return float(self._totals(obj)["subtotal"])

    def get_tax(self, obj):
        return float(self._totals(obj)["tax"])

    def get_shipping(self, obj):
        return float(self._totals(obj)["shipping"])

    def get_total(self, obj):
        return float(self._totals(obj)["total"])

    def get_total_price(self, obj):
        return float(self._totals(obj)["total"])

    def get_total_items(self, obj):
        return sum(item.quantity for item in obj.items.all())


class AddToCartSerializer(serializers.Serializer):
    product_id = serializers.IntegerField()
    quantity = serializers.IntegerField(min_value=1, default=1)

    def validate_product_id(self, value):
        if not Product.objects.filter(id=value).exists():
            raise serializers.ValidationError("Product not found.")
        return value


class UpdateCartItemSerializer(serializers.Serializer):
    quantity = serializers.IntegerField(min_value=1)
