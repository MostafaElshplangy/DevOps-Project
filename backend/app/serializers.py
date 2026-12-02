from rest_framework import serializers
from .models import Category, Product, Order


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "slug"]


class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    stock_quantity = serializers.IntegerField(source="stock", read_only=True)
    is_in_stock = serializers.SerializerMethodField()
    primary_image = serializers.SerializerMethodField()
    images = serializers.SerializerMethodField()

    def get_is_in_stock(self, obj):
        return obj.stock > 0

    def get_primary_image(self, obj):
        if not obj.image_url:
            return None
        return {
            "id": obj.id,
            "image": obj.image_url,
            "is_primary": True,
            "alt_text": obj.name,
        }

    def get_images(self, obj):
        image = self.get_primary_image(obj)
        return [image] if image else []

    class Meta:
        model = Product
        fields = [
            "id",
            "category",
            "category_name",
            "name",
            "description",
            "price",
            "stock",
            "stock_quantity",
            "is_in_stock",
            "image_url",
            "primary_image",
            "images",
            "created_at",
        ]


class OrderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = [
            "id",
            "customer_name",
            "customer_email",
            "total_amount",
            "status",
            "created_at",
        ]
