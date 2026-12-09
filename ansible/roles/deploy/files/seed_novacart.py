from decimal import Decimal
from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import transaction

from apps.products.models import Category, Product, ProductImage
from apps.sellers.models import SellerProfile


User = get_user_model()


SELLER_EMAIL = "demo-seller@novacart.local"


PRODUCTS = [
    {
        "sku": "DEMO-ROBOT-001",
        "name": "Smart Robot Vacuum",
        "category": "Electronics",
        "description": "Autonomous cleaning robot for home and office.",
        "price": Decimal("299.99"),
        "stock_quantity": 15,
        "image": "smart-robot-vacuum.jpg",
    },
    {
        "sku": "DEMO-KEYBOARD-001",
        "name": "USB-C Mechanical Keyboard",
        "category": "Accessories",
        "description": "Tactile mechanical keyboard.",
        "price": Decimal("89.50"),
        "stock_quantity": 30,
        "image": "usb-c-mechanical-keyboard.jpg",
    },
    {
        "sku": "DEMO-PHONE-001",
        "name": "Nova X Smartphone",
        "category": "Electronics",
        "description": "Modern smartphone with advanced features.",
        "price": Decimal("699.99"),
        "stock_quantity": 12,
        "image": "nova-x-smartphone.jpg",
    },
    {
        "sku": "DEMO-LAPTOP-001",
        "name": "NovaBook Pro 14",
        "category": "Electronics",
        "description": "Professional laptop for productivity.",
        "price": Decimal("1199.00"),
        "stock_quantity": 8,
        "image": "novabook-pro-14.jpg",
    },
    {
        "sku": "DEMO-HEADPHONES-001",
        "name": "Wireless Headphones",
        "category": "Accessories",
        "description": "Wireless headphones with noise cancellation.",
        "price": Decimal("129.99"),
        "stock_quantity": 25,
        "image": "wireless-headphones.jpg",
    },
]


@transaction.atomic
def seed_novacart():

    print("\nStarting NovaCart Demo Data Setup...")

    # 1. Create Demo Seller

    seller, created = User.objects.get_or_create(
        email=SELLER_EMAIL,
        defaults={
            "first_name": "NovaCart",
            "last_name": "Demo Seller",
            "role": "seller",
            "status": "approved",
            "is_active": True,
            "is_verified": True,
            "is_deleted": False,
        },
    )

    if seller.role != "seller":
        raise ValueError(
            "Demo seller email already belongs to another user role."
        )

    if created:
        seller.set_unusable_password()

    seller.role = "seller"
    seller.status = "approved"
    seller.is_active = True
    seller.is_verified = True
    seller.is_deleted = False

    seller.save()

    print("Demo Seller ready:", seller.email)

    # 2. Create Seller Profile

    profile, _ = SellerProfile.objects.get_or_create(
        user=seller,
        defaults={
            "shop_name": "NovaCart Demo Store",
            "shop_description": "Demo store for local development.",
        },
    )

    print("Seller Profile ready:", profile.shop_name)

    # 3. Create Categories

    categories = {}

    category_data = {
        "Electronics": "Electronic devices and technology.",
        "Accessories": "Computer and electronic accessories.",
    }

    for name, description in category_data.items():

        category, _ = Category.objects.get_or_create(
            name=name,
            defaults={
                "description": description,
                "is_active": True,
            },
        )

        if not category.is_active:
            category.is_active = True
            category.save(update_fields=["is_active"])

        categories[name] = category

        print("Category ready:", name)

    # 4. Verify Images Exist

    for item in PRODUCTS:

        image_path = (
            Path(settings.MEDIA_ROOT)
            / "products"
            / item["image"]
        )

        if not image_path.is_file():
            raise FileNotFoundError(
                f"Product image not found: {image_path}"
            )

    # 5. Create Products and Images

    for item in PRODUCTS:

        product, created = Product.objects.update_or_create(
            sku=item["sku"],
            defaults={
                "name": item["name"],
                "category": categories[item["category"]],
                "seller": seller,
                "description": item["description"],
                "price": item["price"],
                "stock_quantity": item["stock_quantity"],
                "approval_status": Product.ApprovalStatus.APPROVED,
                "is_active": True,
                "is_deleted": False,
            },
        )

        image_name = f"products/{item['image']}"

        ProductImage.objects.filter(
            product=product
        ).exclude(
            image=image_name
        ).update(
            is_primary=False
        )

        ProductImage.objects.update_or_create(
            product=product,
            image=image_name,
            defaults={
                "is_primary": True,
                "alt_text": item["name"],
            },
        )

        action = "Created" if created else "Updated"

        print(f"{action}: {product.name}")

    # 6. Final Report

    print("\n========== NOVACART SEED REPORT ==========")

    print("Seller:", User.objects.filter(
        email=SELLER_EMAIL
    ).count())

    print("Categories:", Category.objects.count())

    print("Products:", Product.objects.filter(
        sku__startswith="DEMO-",
        is_deleted=False
    ).count())

    print("Product Images:", ProductImage.objects.filter(
        product__sku__startswith="DEMO-",
        is_primary=True
    ).count())

    print("\nNovaCart Seed Completed Successfully!")


seed_novacart()
