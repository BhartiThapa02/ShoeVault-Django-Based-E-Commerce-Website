from .cart import FREE_SHIPPING_FROM, SHIPPING_FEE, Cart
from .models import Category


def store(request):
    """What every shop page needs: the cart, the category menu and the shipping rules."""
    if request.path.startswith('/admin/'):
        return {}
    known = 'cart' in request.session
    return {
        'cart': Cart.of(request),
        'cart_known': known,
        'nav_categories': Category.objects.filter(products__is_active=True).distinct().order_by('id')[:5],
        'free_shipping_from': FREE_SHIPPING_FROM,
        'shipping_fee': SHIPPING_FEE,
    }
