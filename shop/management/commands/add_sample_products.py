"""
Management command to add 12 sample shoe products with Unsplash images
Run: python manage.py add_sample_products
"""
from django.core.management.base import BaseCommand
from shop.models import Category, Product

class Command(BaseCommand):
    help = 'Add 12 sample shoe products with Unsplash images'

    def handle(self, *args, **options):
        # Create categories if they don't exist
        sneakers_cat, _ = Category.objects.get_or_create(
            name='Sneakers',
            defaults={'slug': 'sneakers'}
        )
        boots_cat, _ = Category.objects.get_or_create(
            name='Boots',
            defaults={'slug': 'boots'}
        )
        casual_cat, _ = Category.objects.get_or_create(
            name='Casual',
            defaults={'slug': 'casual'}
        )
        sports_cat, _ = Category.objects.get_or_create(
            name='Sports',
            defaults={'slug': 'sports'}
        )

        # Sample products with Unsplash images
        products_data = [
            {
                'name': 'Nike Air Max 270',
                'description': 'Premium running shoes with Air Max cushioning. Perfect for daily runs and workouts. Lightweight and comfortable design.',
                'price': 8999.00,
                'category': sneakers_cat,
                'image_url': 'https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=800&q=80',
                'rating': 4.8,
                'stock': 50
            },
            {
                'name': 'Adidas Ultraboost 22',
                'description': 'High-performance running shoes with Boost technology. Maximum comfort and energy return for your runs.',
                'price': 12999.00,
                'category': sports_cat,
                'image_url': 'https://images.unsplash.com/photo-1605348532760-6753d2c43329?w=800&q=80',
                'rating': 4.7,
                'stock': 45
            },
            {
                'name': 'Converse Chuck Taylor All Star',
                'description': 'Classic canvas sneakers with timeless design. Perfect for casual wear and everyday style.',
                'price': 4499.00,
                'category': casual_cat,
                'image_url': 'https://images.unsplash.com/photo-1460353581641-37baddab0fa2?w=800&q=80',
                'rating': 4.5,
                'stock': 100
            },
            {
                'name': 'Puma RS-X3',
                'description': 'Retro-inspired sneakers with modern comfort technology. Bold design with superior cushioning.',
                'price': 6999.00,
                'category': sneakers_cat,
                'image_url': 'https://images.unsplash.com/photo-1606107557195-0e29a4b5b4aa?w=800&q=80',
                'rating': 4.6,
                'stock': 60
            },
            {
                'name': 'Reebok Classic Leather',
                'description': 'Iconic leather sneakers with vintage style. Durable construction and timeless appeal.',
                'price': 5499.00,
                'category': casual_cat,
                'image_url': 'https://images.unsplash.com/photo-1595950653106-6c9ebd614d3a?w=800&q=80',
                'rating': 4.4,
                'stock': 70
            },
            {
                'name': 'Vans Old Skool',
                'description': 'Classic skateboarding shoes with signature side stripe. Durable suede and canvas construction.',
                'price': 4999.00,
                'category': casual_cat,
                'image_url': 'https://images.unsplash.com/photo-1579338559194-a162d19bf842?w=800&q=80',
                'rating': 4.5,
                'stock': 80
            },
            {
                'name': 'New Balance 574',
                'description': 'Versatile lifestyle sneakers with ENCAP midsole technology. Comfortable for all-day wear.',
                'price': 6499.00,
                'category': casual_cat,
                'image_url': 'https://images.unsplash.com/photo-1549298916-b41d501d3772?w=800&q=80',
                'rating': 4.6,
                'stock': 55
            },
            {
                'name': 'Jordan 1 Retro High',
                'description': 'Basketball-inspired high-top sneakers with premium leather. Iconic design and superior quality.',
                'price': 14999.00,
                'category': sports_cat,
                'image_url': 'https://images.unsplash.com/photo-1597045566677-8cf032ed6634?w=800&q=80',
                'rating': 4.9,
                'stock': 30
            },
            {
                'name': 'Timberland 6-Inch Boots',
                'description': 'Premium waterproof leather boots. Perfect for outdoor adventures and rugged terrain.',
                'price': 12999.00,
                'category': boots_cat,
                'image_url': 'https://images.unsplash.com/photo-1608256246200-53bd5496d8ad?w=800&q=80',
                'rating': 4.7,
                'stock': 40
            },
            {
                'name': 'ASICS Gel-Kayano 28',
                'description': 'Advanced stability running shoes with GEL technology. Ideal for long-distance runners.',
                'price': 10999.00,
                'category': sports_cat,
                'image_url': 'https://images.unsplash.com/photo-1560769629-975ec94e6a86?w=800&q=80',
                'rating': 4.8,
                'stock': 35
            },
            {
                'name': 'Air Jordan 4 Retro',
                'description': 'Classic basketball sneakers with visible Air-Sole units. Premium materials and iconic design.',
                'price': 15999.00,
                'category': sports_cat,
                'image_url': 'https://images.unsplash.com/photo-1605348532760-6753d2c43329?w=800&q=80',
                'rating': 4.9,
                'stock': 25
            },
            {
                'name': 'Dr. Martens 1460 Boots',
                'description': 'Classic 8-eyelet boots with air-cushioned sole. Durable leather construction and timeless style.',
                'price': 9999.00,
                'category': boots_cat,
                'image_url': 'https://images.unsplash.com/photo-1605812860427-4024433a70fd?w=800&q=80',
                'rating': 4.6,
                'stock': 50
            },
        ]

        created_count = 0
        updated_count = 0

        for product_data in products_data:
            product, created = Product.objects.update_or_create(
                name=product_data['name'],
                defaults={
                    'description': product_data['description'],
                    'price': product_data['price'],
                    'category': product_data['category'],
                    'image_url': product_data['image_url'],
                    'rating': product_data['rating'],
                    'stock': product_data['stock'],
                    'is_active': True
                }
            )
            if created:
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'Created: {product.name}')
                )
            else:
                updated_count += 1
                self.stdout.write(
                    self.style.WARNING(f'Updated: {product.name}')
                )

        self.stdout.write(
            self.style.SUCCESS(
                f'\nSuccessfully processed {len(products_data)} products!\n'
                f'Created: {created_count}\n'
                f'Updated: {updated_count}'
            )
        )

