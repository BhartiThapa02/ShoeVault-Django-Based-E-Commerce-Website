import json
import secrets
from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import F, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .cart import Cart, CartError
from .forms import CheckoutForm, ContactForm
from .models import Category, HeroSlide, Order, OrderItem, Product, ProductSize

SORT_OPTIONS = {
    'newest': ('Newest', ['-created_at', '-id']),
    'price-low': ('Price: low to high', ['price', '-id']),
    'price-high': ('Price: high to low', ['-price', '-id']),
    'rating': ('Best rated', ['-rating', '-id']),
}


def active_products():
    return Product.objects.filter(is_active=True).select_related('category').prefetch_related('sizes')


def generate_order_number():
    """Generate an order number no other order uses"""
    while True:
        number = 'ORD' + ''.join(secrets.choice('0123456789') for _ in range(10))
        if not Order.objects.filter(order_number=number).exists():
            return number


# ---------------------------------------------------------------- Home and shop

def home(request):
    """Home page: hero, categories, new arrivals and best rated"""
    products = active_products()

    categories = []
    for category in Category.objects.order_by('id'):
        cover = products.filter(category=category).first()
        if cover:
            categories.append({'category': category, 'image_url': cover.image_url})

    return render(request, 'shop/home.html', {
        'slides': HeroSlide.objects.filter(is_active=True),
        'categories': categories[:4],
        'new_arrivals': products[:8],
        'best_rated': products.order_by('-rating', '-id')[:4],
        'brands': Product.objects.filter(is_active=True).exclude(brand='')
                  .order_by('brand').values_list('brand', flat=True).distinct(),
    })


def _price(value):
    """Read a price typed in the filter. Anything that is not a sensible number is ignored."""
    try:
        number = Decimal(value or '')
    except InvalidOperation:
        return None
    return number if number.is_finite() and 0 <= number < 10**8 else None


def shop_view(request):
    """Shop page: search, filters, sorting and pages"""
    products = active_products()

    category = Category.objects.filter(slug=request.GET.get('category', '')).first()
    query = request.GET.get('q', '').strip()[:100]
    brands = [b for b in request.GET.getlist('brand') if b]
    sizes = [s for s in request.GET.getlist('size') if s]
    min_price, max_price = _price(request.GET.get('min')), _price(request.GET.get('max'))
    sort = request.GET.get('sort')
    if sort not in SORT_OPTIONS:
        sort = 'newest'

    if category:
        products = products.filter(category=category)
    for word in query.split():
        products = products.filter(
            Q(name__icontains=word) | Q(brand__icontains=word)
            | Q(description__icontains=word) | Q(category__name__icontains=word))
    if brands:
        products = products.filter(brand__in=brands)
    if sizes:
        products = products.filter(
            pk__in=ProductSize.objects.filter(size__in=sizes, stock__gt=0).values('product'))
    if min_price is not None:
        products = products.filter(price__gte=min_price)
    if max_price is not None:
        products = products.filter(price__lte=max_price)

    all_sizes = sorted(
        {s.size: s for s in ProductSize.objects.filter(product__is_active=True).order_by()}.values(),
        key=lambda s: s.sort_key)

    return render(request, 'shop/shop.html', {
        'page': Paginator(products.order_by(*SORT_OPTIONS[sort][1]), 12).get_page(request.GET.get('page')),
        'categories': Category.objects.filter(products__is_active=True).distinct().order_by('id'),
        'category': category,
        'query': query,
        'all_brands': Product.objects.filter(is_active=True).exclude(brand='')
                      .order_by('brand').values_list('brand', flat=True).distinct(),
        'all_sizes': [s.size for s in all_sizes],
        'selected_brands': brands,
        'selected_sizes': sizes,
        'min_price': min_price,
        'max_price': max_price,
        'sort': sort,
        'sort_options': [(key, label) for key, (label, _) in SORT_OPTIONS.items()],
        'filter_count': len(brands) + len(sizes) + (min_price is not None) + (max_price is not None),
    })


def product_detail(request, slug):
    """Product detail page"""
    product = get_object_or_404(active_products().prefetch_related('images'), slug=slug)
    others = active_products().exclude(pk=product.pk)
    related = list(others.filter(category=product.category)[:4])
    if len(related) < 4:
        related += list(others.exclude(category=product.category)[:4 - len(related)])

    return render(request, 'shop/product_detail.html', {
        'product': product,
        'related_products': related,
    })


# ------------------------------------------------------------------------ Cart

def _wants_json(request):
    return request.headers.get('X-Requested-With') == 'XMLHttpRequest'


def _cart_json(request, error='', status=200):
    """Everything the slide-in cart needs to redraw itself."""
    cart = Cart.of(request)
    return JsonResponse({
        'error': error,
        'notices': [str(m) for m in messages.get_messages(request)],
        'count': cart.count,
        'cart': cart.as_dict(),
        'html': render_to_string('shop/partials/cart_drawer.html', {'cart': cart}, request=request),
    }, status=status)


def _go_back(request):
    previous = request.META.get('HTTP_REFERER', '')
    if url_has_allowed_host_and_scheme(previous, {request.get_host()}, request.is_secure()):
        return redirect(previous)
    return redirect('shop')


@require_POST
def add_to_cart(request, product_id):
    """Add a product to the cart"""
    product = get_object_or_404(active_products(), pk=product_id)
    try:
        Cart.of(request).add(product, request.POST.get('size', '').strip())
    except CartError as error:
        if _wants_json(request):
            return _cart_json(request, str(error), status=409)
        messages.error(request, str(error))
        return _go_back(request)

    if _wants_json(request):
        return _cart_json(request)
    messages.success(request, f'{product.name} added to cart.')
    return _go_back(request)


@require_POST
def update_cart(request):
    """Change a quantity or remove an item"""
    try:
        Cart.of(request).change(request.POST.get('key', ''), request.POST.get('action', ''))
    except CartError as error:
        if _wants_json(request):
            return _cart_json(request, str(error), status=409)
        messages.error(request, str(error))
    return _cart_json(request) if _wants_json(request) else redirect('cart')


@require_POST
def sync_cart(request):
    """
    Refill the cart from the browser's copy after the session has expired.
    When the session already has a cart, that cart wins, so removed items stay removed.
    """
    try:
        saved = json.loads(request.body).get('cart')
    except (ValueError, AttributeError):
        return JsonResponse({'error': 'Invalid request'}, status=400)
    Cart.of(request).restore(saved)
    return _cart_json(request)


def cart_view(request):
    """Cart page"""
    return render(request, 'shop/cart.html')


# -------------------------------------------------------------------- Checkout

@transaction.atomic
def _place_order(order, cart):
    """Save the order and take the shoes out of stock, or change nothing at all."""
    ids = [line.product.id for line in cart.lines]
    # Lock the products so two customers cannot buy the same last pair.
    products = {p.id: p for p in Product.objects.select_for_update().filter(
        pk__in=ids, is_active=True).order_by('pk')}

    for line in cart.lines:
        product = products.get(line.product.id)
        if not product or product.price != line.product.price:
            raise CartError(f'{line.product.name} has just changed. Check your cart and try again.')
        if line.size:
            stock = ProductSize.objects.filter(product=product, size=line.size, stock__gte=line.quantity)
        else:
            stock = Product.objects.filter(pk=product.pk, stock__gte=line.quantity)
        if not stock.update(stock=F('stock') - line.quantity):
            raise CartError(f'{product.name} has just sold out in that size or quantity. Check your cart and try again.')

    order.order_number = generate_order_number()
    order.shipping_amount = cart.shipping
    order.total_amount = cart.total
    order.payment_method = 'COD'
    order.stock_taken = True
    order.save()
    for line in cart.lines:
        OrderItem.objects.create(order=order, product=line.product, size=line.size,
                                 quantity=line.quantity, price=line.product.price)
        if line.size:
            line.product.refresh_stock()


def checkout(request):
    """Checkout page (Cash on Delivery)"""
    cart = Cart.of(request)
    if not cart.lines:
        messages.warning(request, 'Your cart is empty.')
        return redirect('cart')

    form = CheckoutForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        if request.POST.get('total') != str(cart.total):
            messages.warning(request, 'Your cart changed while you were checking out. Check the new total, then place your order.')
        else:
            order = form.save(commit=False)
            try:
                _place_order(order, cart)
            except CartError as error:
                messages.error(request, str(error))
                return redirect('cart')
            cart.clear()
            _allow_order(request, order)
            return redirect('order_confirmation', order_number=order.order_number)

    return render(request, 'shop/checkout.html', {'form': form})


def _allow_order(request, order):
    """Remember that this visitor may open this order."""
    request.session['orders'] = (request.session.get('orders', []) + [order.order_number])[-20:]


def order_confirmation(request, order_number):
    """
    Order page. It holds a name, phone number and address, so only the customer who
    placed it, someone who knows the email on the order, or staff can open it.
    """
    order = Order.objects.filter(order_number=order_number).first()

    if request.method == 'POST':
        email = request.POST.get('email', '').strip().lower()
        if order and email and email == order.customer_email.lower():
            _allow_order(request, order)
            return redirect('order_confirmation', order_number=order_number)
        messages.error(request, 'That email does not match this order.')

    allowed = order and (order_number in request.session.get('orders', []) or request.user.is_staff)
    if not allowed:
        # The same page for a wrong number, so it does not reveal which orders exist.
        return render(request, 'shop/order_locked.html', {'order_number': order_number}, status=403)
    return render(request, 'shop/order_confirmation.html', {'order': order})


# ----------------------------------------------------------------- Information

def about_us(request):
    """About Us page"""
    return render(request, 'shop/about_us.html')


def contact(request):
    """Contact page: saves the message so it can be read in the admin panel"""
    form = ContactForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Message sent. We will reply by email.')
        return redirect('contact')
    return render(request, 'shop/contact.html', {'form': form})


def shipping_info(request):
    """Shipping Information page"""
    return render(request, 'shop/shipping_info.html')


def returns(request):
    """Returns Policy page"""
    return render(request, 'shop/returns.html')


def faq(request):
    """FAQ page"""
    return render(request, 'shop/faq.html')
