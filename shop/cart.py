"""
The shopping cart.

The session holds only product, size and quantity: {"12:8": 2}. Names, prices and
stock are always read from the database, so the cart can never show an old price.
"""
from dataclasses import dataclass
from decimal import Decimal

from django.contrib import messages

from .models import Product

FREE_SHIPPING_FROM = Decimal('2999')
SHIPPING_FEE = Decimal('99')
MAX_PER_ITEM = 10


class CartError(Exception):
    """A problem the customer can fix. The text is shown to them."""


@dataclass
class CartLine:
    key: str
    product: Product
    size: str
    quantity: int
    available: int

    @property
    def total(self):
        return self.product.price * self.quantity

    @property
    def can_add_more(self):
        return self.quantity < min(self.available, MAX_PER_ITEM)


def make_key(product_id, size=''):
    return f'{product_id}:{size}'


def available_stock(product, size):
    """How many can be bought. None means this size does not exist (or none was chosen)."""
    sizes = {s.size: s.stock for s in product.sizes.all()}
    if sizes:
        return sizes.get(size)
    return None if size else max(product.stock, 0)


class Cart:
    def __init__(self, request):
        self.request = request
        self.session = request.session
        self.lines = []
        self._load()

    @classmethod
    def of(cls, request):
        """One cart per request, so pages do not load it twice."""
        if not hasattr(request, '_shoevault_cart'):
            request._shoevault_cart = cls(request)
        return request._shoevault_cart

    def _load(self):
        stored = self.session.get('cart') or {}
        wanted = {}
        for key, quantity in stored.items():
            product_id, _, size = str(key).partition(':')
            if isinstance(quantity, dict):  # carts saved by the previous version of the site
                quantity = quantity.get('quantity', 1)
            if product_id.isdigit() and isinstance(quantity, int) and quantity > 0:
                wanted[make_key(product_id, size)] = (int(product_id), size, quantity)

        products = Product.objects.filter(is_active=True).prefetch_related('sizes').in_bulk(
            {product_id for product_id, _, _ in wanted.values()}) if wanted else {}

        for key, (product_id, size, quantity) in wanted.items():
            product = products.get(product_id)
            available = available_stock(product, size) if product else None
            if not available:
                name = product.name if product else 'An item'
                messages.warning(self.request, f'{name} is no longer available in that size, so we removed it from your cart.')
                continue
            allowed = min(quantity, available, MAX_PER_ITEM)
            if allowed < quantity:
                messages.warning(self.request, f'Only {allowed} of {product.name} can be ordered. We updated your cart.')
            self.lines.append(CartLine(key, product, size, allowed, available))

        if stored != self.as_dict():
            self._save()

    def _save(self):
        self.session['cart'] = self.as_dict()
        self.session.modified = True

    def _find(self, key):
        return next((line for line in self.lines if line.key == key), None)

    def as_dict(self):
        return {line.key: line.quantity for line in self.lines}

    def add(self, product, size='', quantity=1):
        available = available_stock(product, size)
        if available is None:
            raise CartError('Choose a size first.')
        if available == 0:
            raise CartError('That size is sold out.' if size else f'{product.name} is sold out.')
        key = make_key(product.id, size)
        line = self._find(key)
        total = quantity + (line.quantity if line else 0)
        if total > available:
            raise CartError(f'Only {available} left in stock' + (', and they are already in your cart.' if line else '.'))
        if total > MAX_PER_ITEM:
            raise CartError(f'You can order up to {MAX_PER_ITEM} of the same shoe.')
        if line:
            line.quantity = total
        else:
            self.lines.append(CartLine(key, product, size, quantity, available))
        self._save()

    def change(self, key, action):
        line = self._find(key)
        if not line:
            return
        if action == 'increase':
            self.add(line.product, line.size)
            return
        if action == 'decrease' and line.quantity > 1:
            line.quantity -= 1
        elif action in ('decrease', 'remove'):
            self.lines.remove(line)
        self._save()

    def restore(self, saved):
        """Refill a brand-new session from the copy kept in the browser."""
        if 'cart' in self.session or not isinstance(saved, dict):
            return
        self.session['cart'] = {str(k)[:40]: v for k, v in list(saved.items())[:50] if isinstance(v, int)}
        self.lines = []
        self._load()

    def clear(self):
        self.lines = []
        self._save()

    @property
    def count(self):
        return sum(line.quantity for line in self.lines)

    @property
    def subtotal(self):
        return sum((line.total for line in self.lines), Decimal('0'))

    @property
    def shipping(self):
        if not self.lines or self.subtotal >= FREE_SHIPPING_FROM:
            return Decimal('0')
        return SHIPPING_FEE

    @property
    def total(self):
        return self.subtotal + self.shipping

    @property
    def left_for_free_shipping(self):
        return max(FREE_SHIPPING_FROM - self.subtotal, Decimal('0'))
