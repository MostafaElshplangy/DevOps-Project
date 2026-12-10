from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("orders", "0002_alter_order_status"),
    ]

    operations = [
        migrations.AddField(
            model_name="order",
            name="payment_method",
            field=models.CharField(
                choices=[
                    ("cash_on_delivery", "Cash on delivery (demo)"),
                    ("card_demo", "Card (demo only)"),
                    ("wallet_demo", "Wallet (demo only)"),
                ],
                default="cash_on_delivery",
                max_length=30,
            ),
        ),
        migrations.AddField(
            model_name="order",
            name="is_demo",
            field=models.BooleanField(default=True),
        ),
    ]
