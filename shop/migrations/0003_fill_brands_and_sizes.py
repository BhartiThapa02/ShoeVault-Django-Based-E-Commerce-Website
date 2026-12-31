"""Give existing products a brand and sizes. Total stock stays exactly the same."""
from django.db import migrations

# Checked in this order against the product name.
BRANDS = [
    ('jordan', 'Jordan'), ('nike', 'Nike'), ('air force', 'Nike'), ('air max', 'Nike'),
    ('adidas', 'Adidas'), ('converse', 'Converse'), ('puma', 'Puma'), ('reebok', 'Reebok'),
    ('vans', 'Vans'), ('new balance', 'New Balance'), ('timberland', 'Timberland'),
    ('asics', 'ASICS'), ('dr. martens', 'Dr. Martens'), ('dr martens', 'Dr. Martens'),
]
SIZES = ['6', '7', '8', '9', '10', '11']


def fill(apps, schema_editor):
    Product = apps.get_model('shop', 'Product')
    ProductSize = apps.get_model('shop', 'ProductSize')
    for product in Product.objects.all():
        name = product.name.lower()
        brand = next((label for word, label in BRANDS if word in name), '')
        stock = max(product.stock, 0)
        Product.objects.filter(pk=product.pk).update(brand=brand, stock=stock)
        each, extra = divmod(stock, len(SIZES))
        ProductSize.objects.bulk_create([
            ProductSize(product=product, size=size, stock=each + (1 if i < extra else 0))
            for i, size in enumerate(SIZES)
        ])


class Migration(migrations.Migration):

    dependencies = [('shop', '0002_store_upgrade')]

    operations = [migrations.RunPython(fill, migrations.RunPython.noop)]
