from uuid import uuid4

from django.apps import apps
from django.db.models import Q
from rest_framework import generics
from rest_framework import permissions
from rest_framework import serializers
from rest_framework import status
from rest_framework.response import Response

from core.permissions import IsAdminUser


def _product_model():
    return apps.get_model("products", "Product")


def _category_model():
    return apps.get_model("products", "Category")


def _resolve_category(value):
    """Accept a category id, slug or name (the admin UI sends a name)."""
    if value in (None, ""):
        return None

    Category = _category_model()
    queryset = Category.objects.all()

    if isinstance(value, int) or (isinstance(value, str) and value.isdigit()):
        return queryset.filter(pk=int(value)).first()

    return (
        queryset.filter(name__iexact=value).first()
        or queryset.filter(slug=value).first()
    )


def serialize_category(category):
    return {
        "id": category.id,
        "name": category.name,
        "slug": category.slug,
        "description": category.description,
        "image": category.image.url if category.image else None,
        "is_active": category.is_active,
        "product_count": category.products.filter(is_deleted=False).count(),
        "created_at": category.created_at.isoformat(),
        "updated_at": category.updated_at.isoformat(),
    }


def serialize_product(product):
    primary_image = next(
        (image for image in product.images.all() if image.is_primary),
        None,
    ) or next(iter(product.images.all()), None)

    return {
        "id": product.id,
        "name": product.name,
        "slug": product.slug,
        "sku": product.sku,
        "description": product.description,
        "price": str(product.price),
        "stock": product.stock_quantity,
        "stock_quantity": product.stock_quantity,
        "category": product.category.name,
        "category_id": product.category_id,
        "seller": product.seller.email if product.seller else None,
        "image_url": primary_image.image.url if primary_image else "",
        "approval_status": product.approval_status,
        "is_active": product.is_active,
        "is_deleted": product.is_deleted,
        "created_at": product.created_at.isoformat(),
        "updated_at": product.updated_at.isoformat(),
    }


def apply_product_update(product, incoming, partial=True):
    """Apply an admin product update from a loosely-typed payload."""
    if not incoming and partial:
        raise serializers.ValidationError("No valid product fields provided.")

    fields_to_save = []

    for field in ("name", "description"):
        if field in incoming:
            setattr(product, field, incoming[field])
            fields_to_save.append(field)

    if "price" in incoming:
        product.price = incoming["price"]
        fields_to_save.append("price")

    stock = incoming.get("stock_quantity", incoming.get("stock"))
    if stock is not None:
        product.stock_quantity = int(stock)
        fields_to_save.append("stock_quantity")

    if "is_active" in incoming:
        product.is_active = bool(incoming["is_active"])
        fields_to_save.append("is_active")

    if "category" in incoming:
        category = _resolve_category(incoming["category"])
        if category is None:
            raise serializers.ValidationError("Category not found.")
        product.category = category
        fields_to_save.append("category")

    if not fields_to_save:
        raise serializers.ValidationError("No valid product fields provided.")

    product.full_clean()
    product.save(update_fields=fields_to_save)
    return product


class CategoryInputSerializer(serializers.Serializer):
    name = serializers.CharField(required=False)
    description = serializers.CharField(required=False)
    is_active = serializers.BooleanField(required=False)


class AdminCategoryListView(generics.GenericAPIView):
    permission_classes = [IsAdminUser]

    def get(self, request, *args, **kwargs):
        Category = _category_model()

        queryset = Category.objects.all().order_by("-created_at")

        search = request.query_params.get("search")
        if search:
            queryset = queryset.filter(name__icontains=search)

        page = self.paginate_queryset(queryset)
        if page is None:
            return Response([serialize_category(c) for c in queryset])

        return self.get_paginated_response(
            [serialize_category(category) for category in page]
        )


class AdminCategoryCreateView(generics.GenericAPIView):
    permission_classes = [IsAdminUser]
    serializer_class = CategoryInputSerializer

    def post(self, request, *args, **kwargs):
        Category = _category_model()

        incoming = request.data or {}

        writable_fields = {
            field.name
            for field in Category._meta.fields
            if field.name not in {
                "id",
                "pk",
                "slug",
                "created_at",
                "updated_at",
            }
        }

        payload = {
            key: value
            for key, value in incoming.items()
            if key in writable_fields
        }

        if not payload:
            raise serializers.ValidationError(
                "No valid category fields provided."
            )

        category = Category(**payload)

        category.full_clean()
        category.save()

        return Response(
            serialize_category(category),
            status=status.HTTP_201_CREATED,
        )


class AdminCategoryDetailView(generics.GenericAPIView):
    permission_classes = [IsAdminUser]

    def get_category(self, pk):
        category = _category_model().objects.filter(pk=pk).first()

        if not category:
            raise serializers.ValidationError("Category not found.")

        return category

    def get(self, request, *args, **kwargs):
        return Response(serialize_category(self.get_category(kwargs.get("pk"))))

    def patch(self, request, *args, **kwargs):
        category = self.get_category(kwargs.get("pk"))

        incoming = request.data or {}

        writable_fields = {
            field.name
            for field in category._meta.fields
            if field.name not in {
                "id",
                "pk",
                "slug",
                "created_at",
                "updated_at",
            }
        }

        payload = {
            key: value
            for key, value in incoming.items()
            if key in writable_fields
        }

        if not payload:
            raise serializers.ValidationError(
                "No valid category fields provided."
            )

        for key, value in payload.items():
            setattr(category, key, value)

        category.full_clean()

        category.save(update_fields=list(payload.keys()))

        return Response(serialize_category(category))

    put = patch

    def delete(self, request, *args, **kwargs):
        category = self.get_category(kwargs.get("pk"))

        category.is_active = False

        category.save(update_fields=["is_active"])

        return Response({"message": "Category disabled successfully"})


class AdminProductApproveView(generics.GenericAPIView):
    permission_classes = [IsAdminUser]

    def patch(self, request, *args, **kwargs):
        Product = _product_model()

        product = Product.objects.filter(pk=kwargs["pk"]).first()

        if not product:
            raise serializers.ValidationError("Product not found.")

        product.approval_status = Product.ApprovalStatus.APPROVED

        product.save(update_fields=["approval_status"])

        return Response(
            {"message": "Product approved successfully."},
            status=status.HTTP_200_OK,
        )


class AdminProductRejectView(generics.GenericAPIView):
    permission_classes = [IsAdminUser]

    def patch(self, request, *args, **kwargs):
        Product = _product_model()

        product = Product.objects.filter(pk=kwargs["pk"]).first()

        if not product:
            raise serializers.ValidationError("Product not found.")

        product.approval_status = Product.ApprovalStatus.REJECTED

        product.save(update_fields=["approval_status"])

        return Response(
            {"message": "Product rejected successfully."},
            status=status.HTTP_200_OK,
        )


class AdminProductCreateView(generics.GenericAPIView):
    permission_classes = [IsAdminUser]

    def post(self, request, *args, **kwargs):
        Product = _product_model()

        incoming = request.data or {}

        name = (incoming.get("name") or "").strip()
        if not name:
            raise serializers.ValidationError("Product name is required.")

        category = _resolve_category(incoming.get("category"))
        if category is None:
            raise serializers.ValidationError("Category not found.")

        seller_id = incoming.get("seller")
        seller = request.user
        if seller_id:
            seller = (
                apps.get_model("users", "User")
                .objects.filter(pk=seller_id)
                .first()
            )
            if seller is None:
                raise serializers.ValidationError("Seller not found.")

        price = incoming.get("price")
        if price in (None, ""):
            raise serializers.ValidationError("Price is required.")

        stock = incoming.get("stock_quantity", incoming.get("stock", 0))

        sku = (incoming.get("sku") or "").strip() or (
            f"ADM-{uuid4().hex[:10].upper()}"
        )

        product = Product.objects.create(
            category=category,
            seller=seller,
            name=name,
            description=incoming.get("description") or "",
            sku=sku,
            price=price,
            stock_quantity=int(stock or 0),
        )

        product.refresh_from_db()

        return Response(
            {
                "message": "Product created successfully.",
                **serialize_product(product),
            },
            status=status.HTTP_201_CREATED,
        )


class AdminProductRestoreView(generics.GenericAPIView):
    permission_classes = [IsAdminUser]

    def patch(self, request, *args, **kwargs):
        Product = _product_model()

        product = Product.objects.filter(pk=kwargs["pk"]).first()

        if not product:
            raise serializers.ValidationError("Product not found.")

        product.is_deleted = False
        product.save(update_fields=["is_deleted"])

        return Response(
            {"message": "Product restored successfully."},
            status=status.HTTP_200_OK,
        )


class AdminProductListView(generics.GenericAPIView):
    permission_classes = [IsAdminUser]

    def get(self, request, *args, **kwargs):
        Product = _product_model()

        queryset = (
            Product.objects.filter(is_deleted=False)
            .select_related("category", "seller")
            .prefetch_related("images")
            .order_by("-created_at")
        )

        search = request.query_params.get("search")
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search)
                | Q(sku__icontains=search)
                | Q(seller__email__icontains=search)
            )

        page = self.paginate_queryset(queryset)
        if page is None:
            return Response([serialize_product(p) for p in queryset])

        return self.get_paginated_response(
            [serialize_product(product) for product in page]
        )


class AdminOrSellerOwnsProductPermission(permissions.BasePermission):
    message = "Only admin or the product owner can perform this action."

    def has_object_permission(self, request, view, obj):
        user = request.user

        if (
            user.is_staff
            or user.is_superuser
            or getattr(user, "role", None) == "admin"
        ):
            return True

        return obj.seller == user


class AdminProductSoftDeleteView(generics.GenericAPIView):
    permission_classes = [
        permissions.IsAuthenticated,
        AdminOrSellerOwnsProductPermission,
    ]

    def get_product(self, pk):
        product = _product_model().objects.filter(pk=pk, is_deleted=False).first()

        if not product:
            raise serializers.ValidationError("Product not found.")

        return product

    def delete(self, request, *args, **kwargs):
        product = self.get_product(kwargs.get("pk"))

        self.check_object_permissions(request, product)

        product.soft_delete()

        return Response({"message": "Product soft deleted successfully"})


class AdminProductUpdateView(generics.GenericAPIView):
    permission_classes = [IsAdminUser]

    def get_product(self, pk):
        product = _product_model().objects.filter(pk=pk, is_deleted=False).first()

        if not product:
            raise serializers.ValidationError("Product not found.")

        return product

    def patch(self, request, *args, **kwargs):
        product = self.get_product(kwargs.get("pk"))

        apply_product_update(product, request.data or {}, partial=True)

        return Response(
            {
                "message": "Product updated successfully",
                **serialize_product(product),
            }
        )

    put = patch


class AdminProductDetailView(AdminProductUpdateView):
    """GET / PUT / PATCH / DELETE on /api/admin/products/<pk>/."""

    def get(self, request, *args, **kwargs):
        return Response(serialize_product(self.get_product(kwargs.get("pk"))))

    def delete(self, request, *args, **kwargs):
        product = self.get_product(kwargs.get("pk"))
        product.soft_delete()
        return Response({"message": "Product soft deleted successfully"})
