"""Tests for the admin panel API contracts used by the Angular admin UI."""
import pytest
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APIClient

from apps.orders.models import Order, OrderItem
from apps.products.models import Category, Product

User = get_user_model()


@pytest.mark.django_db
class TestAdminAPI:
    @pytest.fixture
    def setup_data(self):
        self.client = APIClient()

        self.admin = User.objects.create_user(
            email="admin@novacart.test",
            password="test12345",
            role="admin",
        )
        self.seller = User.objects.create_user(
            email="seller@novacart.test",
            password="test12345",
            role="seller",
            status="approved",
        )
        self.customer = User.objects.create_user(
            email="customer@novacart.test",
            password="test12345",
            role="customer",
            first_name="Carla",
            last_name="Customer",
        )

        self.category = Category.objects.create(
            name="Electronics",
            description="Electronic products",
        )
        self.product = Product.objects.create(
            category=self.category,
            seller=self.seller,
            name="Nova Phone",
            description="A phone",
            sku="SKU-001",
            price="199.99",
            stock_quantity=5,
        )

        self.order = Order.objects.create(
            user=self.customer,
            status=Order.Status.PENDING,
            total_price="199.99",
            address="1 Demo Street",
        )
        OrderItem.objects.create(
            order=self.order,
            product=self.product,
            quantity=1,
            price="199.99",
        )

        self.client.force_authenticate(user=self.admin)

    def test_user_list_returns_frontend_fields(self, setup_data):
        response = self.client.get("/api/admin/users/")

        assert response.status_code == status.HTTP_200_OK
        payload = response.data["data"]
        assert payload["count"] == 3

        customer = next(
            user for user in payload["results"] if user["email"] == self.customer.email
        )
        assert customer["name"] == "Carla Customer"
        assert customer["created_at"]

    def test_user_list_filters_by_is_active(self, setup_data):
        response = self.client.get("/api/admin/users/?is_active=true")

        assert response.status_code == status.HTTP_200_OK
        assert response.data["data"]["count"] == 3

    def test_order_list_is_paginated_with_aliases(self, setup_data):
        response = self.client.get("/api/admin/orders/")

        assert response.status_code == status.HTTP_200_OK
        payload = response.data["data"]
        assert payload["count"] == 1

        order = payload["results"][0]
        assert order["customer_name"] == "Carla Customer"
        assert order["customer_email"] == self.customer.email
        assert order["shipping_address"] == "1 Demo Street"
        assert order["payment_method"]
        assert order["items"][0]["product_name"] == "Nova Phone"
        assert order["items"][0]["subtotal"]

    def test_order_status_alias(self, setup_data):
        response = self.client.patch(
            f"/api/admin/orders/{self.order.id}/status/",
            {"status": "confirmed"},
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.data["order"]["status"] == "confirmed"

        self.order.refresh_from_db()
        assert self.order.status == "confirmed"

    def test_product_list_returns_frontend_fields(self, setup_data):
        response = self.client.get("/api/admin/products/")

        assert response.status_code == status.HTTP_200_OK
        payload = response.data["data"]
        assert payload["count"] == 1

        product = payload["results"][0]
        assert product["stock"] == 5
        assert product["stock_quantity"] == 5
        assert product["category"] == "Electronics"

    def test_product_create_resolves_category_name(self, setup_data):
        response = self.client.post(
            "/api/admin/products/create/",
            {
                "name": "Admin Created Product",
                "description": "Created from the admin panel",
                "category": "Electronics",
                "price": 42.5,
                "stock": 7,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED
        assert response.data["id"]

        product = Product.objects.get(name="Admin Created Product")
        assert product.category == self.category
        assert product.stock_quantity == 7
        assert product.seller == self.admin
        assert product.sku

    def test_product_update_and_delete_aliases(self, setup_data):
        response = self.client.patch(
            f"/api/admin/products/{self.product.id}/",
            {"price": "149.99", "stock": 3, "category": "Electronics"},
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK

        self.product.refresh_from_db()
        assert str(self.product.price) == "149.99"
        assert self.product.stock_quantity == 3

        response = self.client.delete(f"/api/admin/products/{self.product.id}/")
        assert response.status_code == status.HTTP_200_OK

        self.product.refresh_from_db()
        assert self.product.is_deleted is True

    def test_category_list_is_paginated_with_product_count(self, setup_data):
        response = self.client.get("/api/admin/categories/")

        assert response.status_code == status.HTTP_200_OK
        payload = response.data["data"]
        assert payload["count"] == 1
        assert payload["results"][0]["product_count"] == 1

    def test_category_create_update_and_delete(self, setup_data):
        response = self.client.post(
            "/api/admin/categories/create/",
            {"name": "Books", "description": "Reading material"},
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED
        category_id = response.data["id"]
        assert response.data["slug"] == "books"

        response = self.client.patch(
            f"/api/admin/categories/{category_id}/",
            {"description": "Books and magazines"},
            format="json",
        )
        assert response.status_code == status.HTTP_200_OK
        assert response.data["description"] == "Books and magazines"

        response = self.client.put(
            f"/api/admin/categories/{category_id}/",
            {"description": "Updated again"},
            format="json",
        )
        assert response.status_code == status.HTTP_200_OK

        response = self.client.delete(f"/api/admin/categories/{category_id}/")
        assert response.status_code == status.HTTP_200_OK

        Category.objects.get(id=category_id)
        assert Category.objects.get(id=category_id).is_active is False
