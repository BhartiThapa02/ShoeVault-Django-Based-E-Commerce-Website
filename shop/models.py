from decimal import Decimal
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models, transaction
from django.db.models import F, Sum
from django.utils.text import slugify


def unique_slug(instance, value):
    """Slugify `value`, adding -2, -3... if another row already uses it."""
    base = slugify(value)[:45] or 'item'
    slug, number = base, 2
    others = type(instance).objects.exclude(pk=instance.pk)
    while others.filter(slug=slug).exists():
        slug = f'{base}-{number}'
        number += 1
    return slug


class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True, blank=True)

    class Meta:
        verbose_name_plural = 'Categories'

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(self, self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Product(models.Model):
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    brand = models.CharField(max_length=60, blank=True, db_index=True, help_text='For example Nike, Adidas or Puma.')
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    compare_at_price = models.DecimalField(
        'original price', max_digits=10, decimal_places=2, null=True, blank=True,
        help_text='Only fill this in for a real sale. It is shown crossed out when it is higher than the price.')
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')
    image_url = models.URLField('main photo URL', max_length=500, help_text='Unsplash image URL')
    rating = models.DecimalField(max_digits=2, decimal_places=1, default=4.5)
    stock = models.IntegerField(
        default=100,
        help_text='Calculated for you when sizes are listed below. Only type a number here for a product without sizes.')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-created_at', '-id']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(self, self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

    @property
    def on_sale(self):
        return self.compare_at_price is not None and self.compare_at_price > self.price

    @property
    def discount_percent(self):
        if not self.on_sale:
            return 0
        return int((self.compare_at_price - self.price) * 100 / self.compare_at_price)

    @property
    def rating_percent(self):
        return int(self.rating * 20)

    @property
    def size_list(self):
        """Sizes from smallest to largest (so 10 comes after 9, not before 6)."""
        return sorted(self.sizes.all(), key=lambda s: s.sort_key)

    @property
    def gallery(self):
        """Main photo first, then the extra photos."""
        return [self.image_url] + [image.image_url for image in self.images.all()]

    def refresh_stock(self):
        """Make `stock` the total of all sizes."""
        total = self.sizes.aggregate(total=Sum('stock'))['total'] or 0
        Product.objects.filter(pk=self.pk).update(stock=total)
        self.stock = total


class ProductSize(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='sizes')
    size = models.CharField('UK size', max_length=10)
    stock = models.PositiveIntegerField(default=0)

    class Meta:
        constraints = [models.UniqueConstraint(fields=['product', 'size'], name='unique_size_per_product')]

    def __str__(self):
        return f'{self.product.name}, UK {self.size}'

    @property
    def sort_key(self):
        try:
            return (0, float(self.size), '')
        except ValueError:
            return (1, 0, self.size)

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        self.product.refresh_stock()

    def delete(self, *args, **kwargs):
        result = super().delete(*args, **kwargs)
        self.product.refresh_stock()
        return result


class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
    image_url = models.URLField(max_length=500)
    position = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['position', 'id']

    def __str__(self):
        return f'Photo of {self.product.name}'


class HeroSlide(models.Model):
    """One photo in the slider at the top of the homepage."""
    TEXT_POSITIONS = [('left', 'Bottom left'), ('right', 'Bottom right')]

    headline = models.CharField(max_length=60, help_text='Short and bold. Two to five words look best.')
    text = models.CharField(max_length=120, blank=True, help_text='One short line under the headline.')
    button_label = models.CharField(max_length=30, default='Shop now')
    link = models.CharField(
        max_length=300, default='/shop/',
        help_text='Where the button goes, for example /shop/?category=boots or /product/vans-old-skool/')
    image_url = models.URLField('photo URL', max_length=500, help_text='A wide photo, at least 1920 pixels across.')
    text_position = models.CharField(max_length=5, choices=TEXT_POSITIONS, default='right')
    focus_x = models.PositiveSmallIntegerField(
        'photo focus, left to right', default=50, validators=[MaxValueValidator(100)],
        help_text='The part of the photo to keep on narrow screens. 0 is the left edge, 100 is the right edge.')
    focus_y = models.PositiveSmallIntegerField(
        'photo focus, top to bottom', default=50, validators=[MaxValueValidator(100)],
        help_text='0 is the top, 100 is the bottom.')
    position = models.PositiveSmallIntegerField('order', default=0, help_text='Slides with a lower number come first.')
    is_active = models.BooleanField('shown on the site', default=True)

    class Meta:
        ordering = ['position', 'id']

    def __str__(self):
        return self.headline

    @property
    def srcset(self):
        """Smaller files for smaller screens. Only Unsplash can resize photos for us."""
        parts = urlsplit(self.image_url)
        if parts.hostname != 'images.unsplash.com':
            return ''
        query = dict(parse_qsl(parts.query))
        return ', '.join(
            f"{urlunsplit(parts._replace(query=urlencode({**query, 'w': width})))} {width}w"
            for width in (900, 1400, 2000, 2800))


class Order(models.Model):
    PAYMENT_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    order_number = models.CharField(max_length=20, unique=True)
    customer_name = models.CharField(max_length=200)
    customer_email = models.EmailField()
    customer_phone = models.CharField(max_length=15)
    address = models.TextField()
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    pincode = models.CharField(max_length=6)
    shipping_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(max_length=50, default='COD')
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='pending')
    # Orders placed before stock was tracked must not add stock back when cancelled.
    stock_taken = models.BooleanField(default=False, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Order {self.order_number}"

    @property
    def subtotal(self):
        return self.total_amount - self.shipping_amount

    @transaction.atomic
    def return_stock(self):
        """Put the shoes back on sale. Safe to call twice: it only works once."""
        if not Order.objects.filter(pk=self.pk, stock_taken=True).update(stock_taken=False):
            return
        self.stock_taken = False
        for item in self.items.select_related('product'):
            if item.size:
                ProductSize.objects.filter(product=item.product, size=item.size).update(
                    stock=F('stock') + item.quantity)
                if item.product.sizes.exists():
                    item.product.refresh_stock()
            else:
                Product.objects.filter(pk=item.product_id).update(stock=F('stock') + item.quantity)


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    size = models.CharField(max_length=10, blank=True)
    quantity = models.IntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.quantity} x {self.product.name}"

    def get_total(self):
        return self.quantity * self.price


class ContactMessage(models.Model):
    name = models.CharField(max_length=200)
    email = models.EmailField()
    subject = models.CharField(max_length=200, blank=True)
    message = models.TextField(max_length=5000)
    is_answered = models.BooleanField('answered', default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.name}: {self.subject or self.message[:40]}'
