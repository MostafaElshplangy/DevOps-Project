# seed_products.py - Seed 35 products with categories and images
# Run: .\.venv-test\Scripts\python seed_products.py
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth import get_user_model
from decimal import Decimal
from pathlib import Path
from django.conf import settings
from django.utils.text import slugify
from apps.products.models import Category, Product, ProductImage
from django.utils.text import slugify
from django.db import transaction

User = get_user_model()

print("=" * 60)
print("STARTING SEEDING: 35 Products with Categories & Images")
print("=" * 60)

# === 1. Create Categories ===
print("\n[1/5] Creating Categories...")
categories_data = [
    {"name": "Electronics", "description": "Devices and smart electronics"},
    {"name": "Clothing", "description": "Clothing, shoes and accessories"},
    {"name": "Home & Garden", "description": "Home and garden items"},
    {"name": "Sports", "description": "Sports and fitness equipment"},
    {"name": "Books", "description": "Books and literature"},
    {"name": "Computer Accessories", "description": "Keyboards, laptop accessories and everyday computer essentials"},
    {"name": "Audio", "description": "Headphones and personal audio equipment"},
    {"name": "Smart Home", "description": "Connected home devices and smart appliances"},
]

categories = []
for i, cat_data in enumerate(categories_data):
    cat, created = Category.objects.get_or_create(
        name=cat_data["name"],
        defaults={
            "slug": slugify(cat_data["name"]),
            "description": cat_data["description"],
            "is_active": True,
        }
    )
    desired_slug = slugify(cat_data["name"])
    if (not cat.is_active or cat.description != cat_data["description"]
            or cat.slug != desired_slug):
        cat.is_active = True
        cat.description = cat_data["description"]
        cat.slug = desired_slug
        cat.save(update_fields=["is_active", "description", "slug", "updated_at"])
    if created:
        print(f"   ✅ Created category: {cat.name}")
    else:
        print(f"   ⚠️ Reused category: {cat.name}")
    categories.append(cat)

# === 2. Create an inactive catalog owner ===
# Product.seller points directly to User.
# This account is deliberately unable to log in and has no staff privileges.
print("\\n[2/5] Preparing catalog owner...")
seller_email = "catalog-owner@novacart.invalid"
seller_user, seller_created = User.objects.get_or_create(
    email=seller_email,
    defaults={
        "role": "seller",
        "first_name": "Catalog",
        "last_name": "Owner",
        "is_active": False,
        "is_staff": False,
        "is_superuser": False,
    },
)
seller_user.role = "seller"
seller_user.is_active = False
seller_user.is_staff = False
seller_user.is_superuser = False
seller_user.set_unusable_password()
seller_user.save(update_fields=["role", "is_active", "is_staff", "is_superuser", "password"])
print(f"   Catalog owner ready (ID: {seller_user.id}; inactive; no usable password)")

# === 3. Product Data (35 products) ===
print("\n[3/5] Creating 35 Products...")
products_payload = [
    # Electronics (6 products)
    {"name": "Smart Phone X", "description": "Phone with great camera and long battery life", "price": "299.99", "stock": 10, "category_idx": 0, "image_idx": 0},
    {"name": "Wireless Headphones", "description": "Noise cancelling over-ear headphones", "price": "99.99", "stock": 25, "category_idx": 0, "image_idx": 1},
    {"name": "Smart Watch", "description": "Health tracking smartwatch with heart rate monitor", "price": "199.99", "stock": 15, "category_idx": 0, "image_idx": 2},
    {"name": "Tablet Pro", "description": "10-inch tablet with stylus and keyboard cover", "price": "349.99", "stock": 8, "category_idx": 0, "image_idx": 3},
    {"name": "Gaming Laptop", "description": "High-performance gaming laptop with RTX graphics", "price": "1299.99", "stock": 3, "category_idx": 0, "image_idx": 4},
    {"name": "Smart Camera", "description": "4K resolution smart camera with zoom lens", "price": "499.99", "stock": 5, "category_idx": 0, "image_idx": 0},
    # Clothing (6 products)
    {"name": "Cotton T-Shirt", "description": "100% organic cotton comfortable t-shirt", "price": "19.99", "stock": 50, "category_idx": 1, "image_idx": 1},
    {"name": "Jeans Classic", "description": "Classic fit denim jeans, durable and stylish", "price": "45.99", "stock": 30, "category_idx": 1, "image_idx": 2},
    {"name": "Running Shoes", "description": "Lightweight breathable running shoes for marathon", "price": "79.99", "stock": 40, "category_idx": 1, "image_idx": 3},
    {"name": "Winter Jacket", "description": "Warm waterproof winter jacket with hood", "price": "129.99", "stock": 20, "category_idx": 1, "image_idx": 4},
    {"name": "Summer Dress", "description": "Light and flowy summer dress for everyday wear", "price": "34.99", "stock": 35, "category_idx": 1, "image_idx": 0},
    {"name": "Leather Belt", "description": "Genuine leather belt, classic design", "price": "29.99", "stock": 60, "category_idx": 1, "image_idx": 1},
    # Home & Garden (6 products)
    {"name": "Ergonomic Chair", "description": "Office ergonomic chair with lumbar support", "price": "149.99", "stock": 12, "category_idx": 2, "image_idx": 2},
    {"name": "LED Lamp", "description": "Modern LED dimmable desk lamp", "price": "39.99", "stock": 45, "category_idx": 2, "image_idx": 3},
    {"name": "Bed Sheets Set", "description": "4-piece premium cotton bed sheets set", "price": "59.99", "stock": 25, "category_idx": 2, "image_idx": 4},
    {"name": "Kitchen Blender", "description": "High-speed 1500W kitchen blender", "price": "89.99", "stock": 18, "category_idx": 2, "image_idx": 0},
    {"name": "Wall Clock", "description": "Silent wall clock with silent quartz movement", "price": "24.99", "stock": 70, "category_idx": 2, "image_idx": 1},
    {"name": "Plant Pot Set", "description": "3 ceramic plant pots for indoor gardening", "price": "34.99", "stock": 50, "category_idx": 2, "image_idx": 2},
    # Sports (6 products)
    {"name": "Yoga Mat", "description": "Non-slip 6mm yoga mat for all types of yoga", "price": "29.99", "stock": 35, "category_idx": 3, "image_idx": 3},
    {"name": "Dumbbells Set", "description": "2.5kg-5kg adjustable dumbbells set with rack", "price": "89.99", "stock": 15, "category_idx": 3, "image_idx": 4},
    {"name": "Tennis Racket", "description": "Professional tennis racket with graphite frame", "price": "129.99", "stock": 10, "category_idx": 3, "image_idx": 0},
    {"name": "Football", "description": "Size 5 official match football", "price": "39.99", "stock": 100, "category_idx": 3, "image_idx": 1},
    {"name": "Basketball", "description": "Official size 7 basketball for professional play", "price": "49.99", "stock": 80, "category_idx": 3, "image_idx": 2},
    {"name": "Running Shorts", "description": "Moisture-wicking running shorts with built-in liner", "price": "24.99", "stock": 90, "category_idx": 3, "image_idx": 3},
    # Books (6 products)
    {"name": "Python Programming Handbook", "description": "Complete guide to learning Python programming", "price": "45.99", "stock": 20, "category_idx": 4, "image_idx": 4},
    {"name": "Science Fiction Collection", "description": "Best science fiction novels of the decade", "price": "15.99", "stock": 100, "category_idx": 4, "image_idx": 0},
    {"name": "Cooking Masterclass", "description": "Easy recipes for beginners to cook like a chef", "price": "32.99", "stock": 50, "category_idx": 4, "image_idx": 1},
    {"name": "History of Ancient Civilizations", "description": "Detailed history from pyramets to modern era", "price": "38.99", "stock": 30, "category_idx": 4, "image_idx": 2},
    {"name": "Philosophy Basics", "description": "Introduction to critical thinking and logic", "price": "29.99", "stock": 40, "category_idx": 4, "image_idx": 2},
    {"name": "Children's Bedtime Stories", "description": "Classic bedtime stories for kids ages 3-8", "price": "12.99", "stock": 150, "category_idx": 4, "image_idx": 3},
    # New catalog additions
    {"name": "Compact Mechanical Keyboard", "description": "Compact mechanical keyboard with tactile switches and a clean desk-friendly layout", "price": "59.99", "stock": 18, "category_idx": 5, "image_idx": 3},
    {"name": "NovaBook Pro 14", "description": "Slim 14-inch productivity laptop for work, study and everyday multitasking", "price": "899.99", "stock": 6, "category_idx": 5, "image_idx": 1},
    {"name": "Studio Wireless Headphones", "description": "Over-ear wireless headphones with cushioned ear pads and clear everyday audio", "price": "79.99", "stock": 14, "category_idx": 6, "image_idx": 4},
    {"name": "Smart Robot Vacuum", "description": "Smart floor-cleaning robot designed for convenient scheduled home cleaning", "price": "249.99", "stock": 9, "category_idx": 7, "image_idx": 2},
    {"name": "Nova X Smartphone Plus", "description": "Large-screen smartphone with a high-resolution camera and all-day battery", "price": "399.99", "stock": 11, "category_idx": 0, "image_idx": 0},
]

# === 4. Create products with images ===
print("\n[4/5] Creating Products with Images...")
image_files = [
    "nova-x-smartphone.jpg",
    "novabook-pro-14.jpg",
    "smart-robot-vacuum.jpg",
    "usb-c-mechanical-keyboard.jpg",
    "wireless-headphones.jpg",
]

missing_images = [
    filename for filename in image_files
    if not (Path(settings.MEDIA_ROOT) / "products" / filename).is_file()
]
if missing_images:
    raise FileNotFoundError(
        "Missing bundled product images in MEDIA_ROOT/products: "
        + ", ".join(missing_images)
    )

with transaction.atomic():
    for i, p in enumerate(products_payload):
        cat = categories[p["category_idx"]]
        # Cycle through images
        image_name = image_files[p["image_idx"] % len(image_files)]
        image_alt = f"Product image for {p['name']}"
        
        # Create product
        product, created = Product.objects.update_or_create(
            sku=f"NV-{i+1:03d}",
            defaults={
                "name": p["name"],
                "description": p["description"],
                "price": Decimal(p["price"]),
                "stock_quantity": p["stock"],
                "category": cat,
                "seller": seller_user,
                "is_active": True,
                "is_deleted": False,
                "approval_status": "approved",
                "slug": slugify(p["name"]),
            }
        )
        
        # Attach image if product has no primary image
        if not product.images.filter(is_primary=True).exists():
            product.images.create(
                image=f"products/{image_name}",
                is_primary=True,
                alt_text=image_alt
            )
        
        status = "✅ Created" if created else "⚠️ Exists"
        print(f"   {status}: {product.name:20s} - {cat.name:12s} - {str(product.price):>8s} - Image: {image_name}")
    
    created_count = Product.objects.filter(sku__startswith="NV-", is_deleted=False).count()

print(f"\n   ✅ Finished: {created_count} products in database")

# === 5. Summary ===
print("\n[5/5] SEEDING SUMMARY")
print("=" * 60)
print(f"Categories active: {Category.objects.filter(is_active=True).count()}")
print(f"Seed products (active): {Product.objects.filter(sku__startswith='NV-', is_active=True, is_deleted=False).count()}")
print(f"Seed products total: {Product.objects.filter(sku__startswith='NV-').count()}")
print(f"Seller user: {seller_user.email}")
print("=" * 60)
print("SEEDING COMPLETE SUCCESSFULLY!")
print("SEED_CHANGED=1")
print("=" * 60)