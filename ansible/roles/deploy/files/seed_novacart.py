from decimal import Decimal
from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import make_password
from django.db import transaction

from apps.products.models import Category, Product, ProductImage
from apps.sellers.models import SellerProfile

User = get_user_model()

SELLER_EMAIL = "demo-seller@novacart.local"

PRODUCTS = [
    (
        "DEMO-ROBOT-001",
        "Smart Robot Vacuum",
        "Electronics",
        "Autonomous cleaning robot for home and office.",
        "299.99",
        15,
        "smart-robot-vacuum.jpg",
    ),
    (
        "DEMO-KEYBOARD-001",
        "USB-C Mechanical Keyboard",
        "Accessories",
        "Tactile mechanical keyboard.",
        "89.50",
        30,
        "usb-c-mechanical-keyboard.jpg",
    ),
    (
        "DEMO-PHONE-001",
        "Nova X Smartphone",
        "Electronics",
        "Modern smartphone with advanced features.",
        "699.99",
        12,
        "nova-x-smartphone.jpg",
    ),
    (
        "DEMO-LAPTOP-001",
        "NovaBook Pro 14",
        "Electronics",
        "Professional laptop for productivity.",
        "1199.00",
        8,
        "novabook-pro-14.jpg",
    ),
    (
        "DEMO-HEADPHONES-001",
        "Wireless Headphones",
        "Accessories",
        "Wireless headphones with noise cancellation.",
        "129.99",
        25,
        "wireless-headphones.jpg",
    ),
]


@transaction.atomic
def seed_novacart():

    changed = False

    # Create demo seller if missing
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
            "password": make_password(None),
        },
    )

    changed |= created

    if seller.role != "seller":
        raise ValueError("Demo email belongs to another role.")

    # Create seller profile if missing
    profile, created = SellerProfile.objects.get_or_create(
        user=seller,
        defaults={
            "shop_name": "NovaCart Demo Store",
            "shop_description": "Demo store for local development.",
        },
    )

    changed |= created

    # Create categories if missing
    categories = {}

    for name in ["Electronics", "Accessories"]:

        category, created = Category.objects.get_or_create(
            name=name,
            defaults={
                "description": name,
                "is_active": True,
            },
        )

        changed |= created
        categories[name] = category

    # Create missing products and images
    for sku, name, category, description, price, stock, filename in PRODUCTS:

        image_path = Path(settings.MEDIA_ROOT) / "products" / filename

        if not image_path.is_file():
            raise FileNotFoundError(image_path)

        product, created = Product.objects.get_or_create(
            sku=sku,
            defaults={
                "name": name,
                "category": categories[category],
                "seller": seller,
                "description": description,
                "price": Decimal(price),
                "stock_quantity": stock,
                "approval_status": Product.ApprovalStatus.APPROVED,
                "is_active": True,
                "is_deleted": False,
            },
        )

        changed |= created

        if product.seller_id != seller.pk:
            raise ValueError(f"Demo SKU belongs to another seller: {sku}")

        print(f"{'Created' if created else 'Preserved'}: {name}")

        if not product.images.exists():

            ProductImage.objects.create(
                product=product,
                image=f"products/{filename}",
                is_primary=True,
                alt_text=name,
            )

            changed = True

    print("\n========== NOVACART SEED REPORT ==========")

    print("Demo Seller:", seller.email)
    print("Categories:", Category.objects.count())
    print("Products:", Product.objects.count())
    print("Product Images:", ProductImage.objects.count())

    print("NovaCart Seed Completed Successfully!")
    print(f"SEED_CHANGED={int(changed)}")


seed_novacart()
