"""
Management command to add 12 sample shoe products with Unsplash images
Run: python manage.py add_sample_products

Safe to run again. A product that already exists keeps its price, stock, sizes and
text. Only the photos change, and only when they are still the old sample photos.
"""
from django.core.management.base import BaseCommand
from django.db import transaction

from shop.models import Category, Product, ProductImage, ProductSize

SIZES = ['6', '7', '8', '9', '10', '11']


def photo(photo_id, x, y, zoom):
    """A square Unsplash crop centred on (x, y), given as fractions of the photo."""
    return (f'https://images.unsplash.com/photo-{photo_id}?w=1000&h=1000&fit=crop'
            f'&crop=focalpoint&fp-x={x}&fp-y={y}&fp-z={zoom}&q=80')


# 'photo' is the Unsplash photo id, 'main' the main crop and 'close_ups' the extra
# gallery crops, each as (x, y, zoom). 'old_image' is the photo used before the redesign.
PRODUCTS = [
    {
        'name': 'Nike Air Max 270',
        'brand': 'Nike',
        'category': 'Sneakers',
        'description': 'Premium running shoes with Air Max cushioning. Perfect for daily runs and workouts. Lightweight and comfortable design.',
        'price': 8999,
        'rating': 4.8,
        'stock': 50,
        'photo': '1580902215262-9b941bc6eab3',
        'main': (0.5, 0.5, 1),
        'close_ups': [(0.7, 0.65, 2), (0.25, 0.75, 2)],
        'old_image': 'https://images.unsplash.com/photo-1542291026-7eec264c27ff',
    },
    {
        'name': 'Adidas Ultraboost 22',
        'brand': 'Adidas',
        'category': 'Sports',
        'description': 'High-performance running shoes with Boost technology. Maximum comfort and energy return for your runs.',
        'price': 12999,
        'rating': 4.7,
        'stock': 45,
        'photo': '1518002171953-a080ee817e1f',
        'main': (0.55, 0.5, 1.7),
        'close_ups': [(0.56, 0.62, 3), (0.55, 0.32, 3)],
        'old_image': 'https://images.unsplash.com/photo-1605348532760-6753d2c43329',
    },
    {
        'name': 'Converse Chuck Taylor All Star',
        'brand': 'Converse',
        'category': 'Casual',
        'description': 'Classic canvas sneakers with timeless design. Perfect for casual wear and everyday style.',
        'price': 4499,
        'rating': 4.5,
        'stock': 100,
        'photo': '1607522370275-f14206abe5d3',
        'main': (0.35, 0.55, 1),
        'close_ups': [(0.25, 0.42, 2.4), (0.45, 0.78, 2.4)],
        'old_image': 'https://images.unsplash.com/photo-1460353581641-37baddab0fa2',
    },
    {
        'name': 'Puma RS-X3',
        'brand': 'Puma',
        'category': 'Sneakers',
        'description': 'Retro-inspired sneakers with modern comfort technology. Bold design with superior cushioning.',
        'price': 6999,
        'rating': 4.6,
        'stock': 60,
        'photo': '1608231387042-66d1773070a5',
        'main': (0.5, 0.5, 1),
        'close_ups': [(0.5, 0.45, 2.2), (0.27, 0.82, 2.4)],
        'old_image': 'https://images.unsplash.com/photo-1606107557195-0e29a4b5b4aa',
    },
    {
        'name': 'Reebok Classic Leather',
        'brand': 'Reebok',
        'category': 'Casual',
        'description': 'Iconic leather sneakers with vintage style. Durable construction and timeless appeal.',
        'price': 5499,
        'rating': 4.4,
        'stock': 70,
        'photo': '1582231640349-6ea6881fabeb',
        'main': (0.5, 0.42, 1.3),
        'close_ups': [(0.55, 0.42, 2.6), (0.35, 0.52, 2.6)],
        'old_image': 'https://images.unsplash.com/photo-1595950653106-6c9ebd614d3a',
    },
    {
        'name': 'Vans Old Skool',
        'brand': 'Vans',
        'category': 'Casual',
        'description': 'Classic skateboarding shoes with signature side stripe. Durable suede and canvas construction.',
        'price': 4999,
        'rating': 4.5,
        'stock': 80,
        'photo': '1525966222134-fcfa99b8ae77',
        'main': (0.45, 0.38, 1),
        'close_ups': [(0.4, 0.4, 2.2), (0.82, 0.28, 2.2)],
        'old_image': 'https://images.unsplash.com/photo-1579338559194-a162d19bf842',
    },
    {
        'name': 'New Balance 574',
        'brand': 'New Balance',
        'category': 'Casual',
        'description': 'Versatile lifestyle sneakers with ENCAP midsole technology. Comfortable for all-day wear.',
        'price': 6499,
        'rating': 4.6,
        'stock': 55,
        'photo': '1539185441755-769473a23570',
        'main': (0.5, 0.55, 1),
        'close_ups': [(0.5, 0.5, 2.2), (0.27, 0.6, 2.2)],
        'old_image': 'https://images.unsplash.com/photo-1549298916-b41d501d3772',
    },
    {
        'name': 'Jordan 1 Retro High',
        'brand': 'Jordan',
        'category': 'Sports',
        'description': 'Basketball-inspired high-top sneakers with premium leather. Iconic design and superior quality.',
        'price': 14999,
        'rating': 4.9,
        'stock': 30,
        'photo': '1597045566677-8cf032ed6634',
        'main': (0.52, 0.55, 1.2),
        'close_ups': [(0.68, 0.52, 2.6), (0.38, 0.64, 2.6)],
        'old_image': 'https://images.unsplash.com/photo-1597045566677-8cf032ed6634',
    },
    {
        'name': 'Timberland 6-Inch Boots',
        'brand': 'Timberland',
        'category': 'Boots',
        'description': 'Premium waterproof leather boots. Perfect for outdoor adventures and rugged terrain.',
        'price': 12999,
        'rating': 4.7,
        'stock': 40,
        'photo': '1605812860427-4024433a70fd',
        'main': (0.5, 0.52, 1),
        'close_ups': [(0.72, 0.46, 2.2), (0.28, 0.64, 2.2)],
        'old_image': 'https://images.unsplash.com/photo-1608256246200-53bd5496d8ad',
    },
    {
        'name': 'ASICS Gel-Kayano 28',
        'brand': 'ASICS',
        'category': 'Sports',
        'description': 'Advanced stability running shoes with GEL technology. Ideal for long-distance runners.',
        'price': 10999,
        'rating': 4.8,
        'stock': 35,
        'photo': '1575456456278-936c89ccdb7b',
        'main': (0.55, 0.5, 1.1),
        'close_ups': [(0.42, 0.42, 2.4), (0.72, 0.62, 2.4)],
        'old_image': 'https://images.unsplash.com/photo-1560769629-975ec94e6a86',
    },
    {
        'name': 'Air Jordan 4 Retro',
        'brand': 'Jordan',
        'category': 'Sports',
        'description': 'Classic basketball sneakers with visible Air-Sole units. Premium materials and iconic design.',
        'price': 15999,
        'rating': 4.9,
        'stock': 25,
        'photo': '1656335362192-2bc9051b1824',
        'main': (0.53, 0.57, 1),
        'close_ups': [(0.7, 0.62, 2.1), (0.3, 0.42, 2.1)],
        'old_image': 'https://images.unsplash.com/photo-1605348532760-6753d2c43329',
    },
    {
        'name': 'Dr. Martens 1460 Boots',
        'brand': 'Dr. Martens',
        'category': 'Boots',
        'description': 'Classic 8-eyelet boots with air-cushioned sole. Durable leather construction and timeless style.',
        'price': 9999,
        'rating': 4.6,
        'stock': 50,
        'photo': '1747083996241-3d86d9dbab11',
        'main': (0.67, 0.5, 1),
        'close_ups': [(0.55, 0.65, 2.2), (0.76, 0.82, 2.2)],
        'old_image': 'https://images.unsplash.com/photo-1605812860427-4024433a70fd',
    },
]


class Command(BaseCommand):
    help = 'Add 12 sample shoe products with Unsplash images'

    @transaction.atomic
    def handle(self, *args, **options):
        for data in PRODUCTS:
            category = Category.objects.filter(name=data['category']).first()
            category = category or Category.objects.create(name=data['category'])
            main = photo(data['photo'], *data['main'])

            product = Product.objects.filter(name=data['name']).first()
            created = product is None
            if created:
                product = Product.objects.create(
                    name=data['name'], brand=data['brand'], category=category,
                    description=data['description'], price=data['price'],
                    rating=data['rating'], stock=0, image_url=main)
                each, extra = divmod(data['stock'], len(SIZES))
                for i, size in enumerate(SIZES):
                    ProductSize.objects.create(
                        product=product, size=size, stock=each + (1 if i < extra else 0))
                product.refresh_from_db()
            elif product.image_url.startswith(data['old_image']):
                product.image_url = main

            if product.image_url == main:
                if not product.images.exists():
                    for position, close_up in enumerate(data['close_ups']):
                        ProductImage.objects.create(
                            product=product, position=position, image_url=photo(data['photo'], *close_up))
            product.save()

            word = 'Created' if created else 'Checked'
            self.stdout.write(self.style.SUCCESS(f'{word}: {product.name}'))

        self.stdout.write(self.style.SUCCESS(f'\nDone: {len(PRODUCTS)} sample products are ready.'))
