from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.http import JsonResponse
from django.views.decorators.csrf import ensure_csrf_cookie
import json
from .models import Product, Category, Order, OrderItem
from .forms import CheckoutForm
import random
import string


def generate_order_number():
    """Generate a unique order number"""
    return 'ORD' + ''.join(random.choices(string.digits, k=10))


def home(request):
    """Home page with all products"""
    try:
        products = Product.objects.filter(is_active=True)
        categories = Category.objects.all()
    except Exception as e:
        # Handle database errors gracefully
        products = []
        categories = []
        messages.error(request, 'Unable to load products. Please check database connection.')
    
    return render(request, 'shop/home.html', {
        'products': products,
        'categories': categories
    })


def product_detail(request, slug):
    """Product detail page"""
    product = get_object_or_404(Product, slug=slug, is_active=True)
    related_products = Product.objects.filter(
        category=product.category, 
        is_active=True
    ).exclude(id=product.id)[:3]
    
    return render(request, 'shop/product_detail.html', {
        'product': product,
        'related_products': related_products
    })


@require_POST
def add_to_cart(request, product_id):
    """Add product to cart (stored in session and localStorage)"""
    product = get_object_or_404(Product, id=product_id, is_active=True)
    
    cart = request.session.get('cart', {})
    product_id_str = str(product_id)
    
    if product_id_str in cart:
        cart[product_id_str]['quantity'] += 1
    else:
        cart[product_id_str] = {
            'name': product.name,
            'price': str(product.price),
            'quantity': 1,
            'image_url': product.image_url,
            'slug': product.slug
        }
    
    request.session['cart'] = cart
    request.session.modified = True
    messages.success(request, f'{product.name} added to cart!')
    
    # Return JSON response for AJAX requests (to update localStorage)
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'status': 'success',
            'message': f'{product.name} added to cart!',
            'cart': cart
        })
    
    return redirect(request.META.get('HTTP_REFERER', 'home'))


def cart_view(request):
    """View cart - syncs with localStorage"""
    cart = request.session.get('cart', {})
    cart_items = []
    total = 0
    
    try:
        for product_id, item in cart.items():
            if not isinstance(item, dict):
                continue
            
            # Safely get values with defaults
            price = float(item.get('price', 0))
            quantity = int(item.get('quantity', 1))
            item_total = price * quantity
            
            cart_items.append({
                'id': product_id,
                'name': item.get('name', 'Unknown Product'),
                'price': price,
                'quantity': quantity,
                'image_url': item.get('image_url', ''),
                'slug': item.get('slug', ''),
                'item_total': item_total
            })
            total += item_total
    except Exception as e:
        # If there's an error processing cart, clear it and start fresh
        request.session['cart'] = {}
        cart_items = []
        total = 0
    
    # Pass cart data as JSON for localStorage sync
    try:
        cart_json = json.dumps(cart)
    except Exception:
        cart_json = '{}'
    
    return render(request, 'shop/cart.html', {
        'cart_items': cart_items,
        'total': total,
        'cart_json': cart_json
    })


@require_POST
def update_cart(request, product_id):
    """Update cart quantity"""
    cart = request.session.get('cart', {})
    product_id_str = str(product_id)
    action = request.POST.get('action')
    
    if product_id_str in cart:
        if action == 'increase':
            cart[product_id_str]['quantity'] += 1
        elif action == 'decrease':
            if cart[product_id_str]['quantity'] > 1:
                cart[product_id_str]['quantity'] -= 1
            else:
                del cart[product_id_str]
        elif action == 'remove':
            del cart[product_id_str]
    
    request.session['cart'] = cart
    return redirect('cart')


def checkout(request):
    """Checkout page with COD"""
    cart = request.session.get('cart', {})
    
    if not cart:
        messages.warning(request, 'Your cart is empty!')
        return redirect('home')
    
    cart_items = []
    total = 0
    
    for product_id, item in cart.items():
        item_total = float(item['price']) * item['quantity']
        cart_items.append({
            'id': product_id,
            'name': item['name'],
            'price': float(item['price']),
            'quantity': item['quantity'],
            'item_total': item_total
        })
        total += item_total
    
    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.order_number = generate_order_number()
            order.total_amount = total
            order.payment_method = 'COD'
            order.save()
            
            # Create order items
            for product_id, item in cart.items():
                product = Product.objects.get(id=int(product_id))
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=item['quantity'],
                    price=item['price']
                )
            
            # Clear cart from session
            request.session['cart'] = {}
            request.session.modified = True
            
            return redirect('order_confirmation', order_number=order.order_number)
    else:
        form = CheckoutForm()
    
    return render(request, 'shop/cart.html', {
        'cart_items': cart_items,
        'total': total,
        'form': form,
        'checkout': True
    })


def order_confirmation(request, order_number):
    """Order confirmation page"""
    order = get_object_or_404(Order, order_number=order_number)
    return render(request, 'shop/order_confirmation.html', {
        'order': order
    })


def sync_cart(request):
    """API endpoint to sync localStorage cart with server session"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            local_cart = data.get('cart', {})
            
            # Get server session cart
            server_cart = request.session.get('cart', {})
            
            # Merge carts (prefer server cart for conflicts, but add new items from local)
            merged_cart = server_cart.copy()
            
            for product_id, item in local_cart.items():
                if product_id not in merged_cart:
                    # Take the name and price from the database, never from the browser
                    product = Product.objects.filter(id=product_id, is_active=True).first()
                    if product:
                        merged_cart[product_id] = {
                            'name': product.name,
                            'price': str(product.price),
                            'quantity': max(1, int(item.get('quantity', 1))),
                            'image_url': product.image_url,
                            'slug': product.slug,
                        }
                else:
                    # Item exists in both - use the higher quantity
                    merged_cart[product_id]['quantity'] = max(
                        merged_cart[product_id]['quantity'],
                        item.get('quantity', 1)
                    )
            
            # Save merged cart to session
            request.session['cart'] = merged_cart
            request.session.modified = True
            
            # Clear localStorage cart after successful sync
            return JsonResponse({
                'status': 'success',
                'message': 'Cart synced successfully',
                'updated_cart': merged_cart
            })
        except Exception as e:
            return JsonResponse({
                'status': 'error',
                'message': str(e)
            }, status=400)
    
    return JsonResponse({'status': 'error', 'message': 'Invalid request'}, status=405)


def shop_view(request):
    """Shop page - displays all products with filters"""
    try:
        products = Product.objects.filter(is_active=True)
        categories = Category.objects.all()
        
        # Filter by category if provided
        category_slug = request.GET.get('category')
        if category_slug:
            category = Category.objects.filter(slug=category_slug).first()
            if category:
                products = products.filter(category=category)
    except Exception as e:
        products = []
        categories = []
    
    return render(request, 'shop/shop.html', {
        'products': products,
        'categories': categories,
        'selected_category': category_slug
    })


def about_us(request):
    """About Us page"""
    return render(request, 'shop/about_us.html')


def contact(request):
    """Contact page"""
    if request.method == 'POST':
        # Handle contact form submission
        name = request.POST.get('name', '')
        email = request.POST.get('email', '')
        message = request.POST.get('message', '')
        
        # Here you could save to database or send email
        messages.success(request, 'Thank you for contacting us! We will get back to you soon.')
        return redirect('contact')
    
    return render(request, 'shop/contact.html')


def shipping_info(request):
    """Shipping Information page"""
    return render(request, 'shop/shipping_info.html')


def returns(request):
    """Returns Policy page"""
    return render(request, 'shop/returns.html')


def faq(request):
    """FAQ page"""
    return render(request, 'shop/faq.html')