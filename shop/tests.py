import json

from django.contrib.auth import get_user_model
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from .models import Category, ContactMessage, HeroSlide, Order, Product, ProductImage, ProductSize
from .templatetags.shop_tags import inr

ADDRESS = {
    'customer_name': 'Asha Rao', 'customer_email': 'asha@example.com', 'customer_phone': '+91 98765-43210',
    'address': '1 MG Road', 'city': 'Pune', 'state': 'Maharashtra', 'pincode': '411001',
}


@override_settings(SECURE_SSL_REDIRECT=False, STORAGES={
    'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
    'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'}})
class ShopTestCase(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name='Sneakers')
        self.shoe = self.make('Nike Test', 5000, brand='Nike', sizes={'8': 2, '9': 0, '10': 5})
        self.cheap = self.make('Puma Test', 1000, brand='Puma', sizes={'8': 5})

    def make(self, name, price, brand='', sizes=None, **extra):
        product = Product.objects.create(
            name=name, price=price, brand=brand, category=self.category, description='A shoe.',
            image_url='https://images.unsplash.com/photo-1', **extra)
        for size, stock in (sizes or {}).items():
            ProductSize.objects.create(product=product, size=size, stock=stock)
        product.refresh_from_db()
        return product

    def add(self, product, size='8', client=None, **headers):
        return (client or self.client).post(reverse('add_to_cart', args=[product.id]), {'size': size}, **headers)

    def cart(self):
        return self.client.get(reverse('cart')).context['cart']

    def order(self, **changes):
        data = {**ADDRESS, 'total': str(self.cart().total), **changes}
        return self.client.post(reverse('checkout'), data)


class PageTests(ShopTestCase):
    def test_every_page_opens(self):
        ProductImage.objects.create(product=self.shoe, image_url='https://images.unsplash.com/photo-2')
        for name in ['home', 'shop', 'about_us', 'contact', 'shipping_info', 'returns', 'faq', 'cart']:
            self.assertEqual(self.client.get(reverse(name)).status_code, 200, name)
        self.assertEqual(self.client.get(reverse('product_detail', args=[self.shoe.slug])).status_code, 200)

    def test_pages_open_with_an_empty_shop(self):
        Category.objects.all().delete()
        self.assertEqual(self.client.get('/').status_code, 200)
        self.assertEqual(self.client.get('/shop/').status_code, 200)

    def test_hero_slides(self):
        self.assertEqual(self.client.get('/').context['slides'].count(), 4)  # added by the migration
        HeroSlide.objects.update(is_active=False)
        HeroSlide.objects.create(headline='Big news', image_url='https://example.com/a.jpg')
        response = self.client.get('/')
        self.assertContains(response, 'Big news')
        self.assertNotContains(response, 'data-hero-controls')  # one slide needs no arrows
        HeroSlide.objects.all().delete()
        self.assertEqual(self.client.get('/').status_code, 200)

    def test_filters(self):
        def names(query):
            return {p.name for p in self.client.get('/shop/?' + query).context['page'].object_list}
        both = {'Nike Test', 'Puma Test'}
        self.assertEqual(names('q=nike'), {'Nike Test'})
        self.assertEqual(names('brand=Puma'), {'Puma Test'})
        self.assertEqual(names('size=8'), both)
        self.assertEqual(names('size=9'), set())  # exists but sold out
        self.assertEqual(names('max=2000'), {'Puma Test'})
        self.assertEqual(names('min=2000'), {'Nike Test'})
        for nonsense in ['min=abc', 'max=NaN', 'min=1e999999', 'sort=x', 'page=zzz', 'category=none']:
            self.assertEqual(names(nonsense), both, nonsense)

    def test_sorting(self):
        page = self.client.get('/shop/?sort=price-low').context['page']
        self.assertEqual([p.name for p in page.object_list], ['Puma Test', 'Nike Test'])

    def test_price_is_crossed_out_only_on_a_real_sale(self):
        url = reverse('product_detail', args=[self.shoe.slug])
        self.assertNotContains(self.client.get(url), 'Original price')
        Product.objects.filter(pk=self.shoe.pk).update(compare_at_price=10000)
        self.assertContains(self.client.get(url), '50% off')

    def test_rupees(self):
        self.assertEqual(inr(155000), '₹1,55,000')
        self.assertEqual(inr('999.50'), '₹999.50')
        self.assertEqual(inr(12345678), '₹1,23,45,678')

    def test_contact_message_is_saved(self):
        self.client.post(reverse('contact'), {'name': 'A', 'email': 'a@example.com', 'message': 'Hello'})
        self.assertEqual(ContactMessage.objects.get().message, 'Hello')


class CartTests(ShopTestCase):
    def test_first_time_visitor_can_add_to_cart(self):
        client = Client(enforce_csrf_checks=True)
        client.get('/shop/')
        token = client.cookies['csrftoken'].value
        response = self.add(self.shoe, client=client, HTTP_X_CSRFTOKEN=token, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertEqual(response.json()['count'], 1)

    def test_size_is_required_and_must_be_in_stock(self):
        for size in ['', '9', '99']:
            self.add(self.shoe, size)
        self.assertEqual(self.cart().count, 0)

    def test_cannot_add_more_than_stock(self):
        for _ in range(4):
            self.add(self.shoe)
        self.assertEqual(self.cart().count, 2)

    def test_delivery_fee(self):
        self.add(self.cheap)
        self.assertEqual((self.cart().shipping, self.cart().total), (99, 1099))
        self.add(self.cheap)
        self.add(self.cheap)
        self.assertEqual((self.cart().shipping, self.cart().total), (0, 3000))

    def test_price_always_comes_from_the_database(self):
        self.add(self.shoe)
        Product.objects.filter(pk=self.shoe.pk).update(price=4000)
        self.assertEqual(self.cart().total, 4000)

    def test_removed_item_does_not_come_back(self):
        self.add(self.shoe)
        key = f'{self.shoe.id}:8'
        self.client.post(reverse('update_cart'), {'key': key, 'action': 'remove'})
        self.client.post(reverse('sync_cart'), json.dumps({'cart': {key: 1}}), content_type='application/json')
        self.assertEqual(self.cart().count, 0)

    def test_new_session_is_refilled_from_the_browser(self):
        saved = {f'{self.shoe.id}:8': 50, f'{self.shoe.id}:9': 1, 'junk': 1, '7': 'x', '99999:8': 1}
        self.client.post(reverse('sync_cart'), json.dumps({'cart': saved}), content_type='application/json')
        self.assertEqual(self.cart().as_dict(), {f'{self.shoe.id}:8': 2})
        for junk in ['[]', '{"cart": [1]}', 'x', '5']:
            response = Client().post(reverse('sync_cart'), junk, content_type='application/json')
            self.assertLess(response.status_code, 500)

    def test_cart_from_the_old_site_does_not_crash(self):
        session = self.client.session
        session['cart'] = {str(self.shoe.id): {'name': 'x', 'price': '1', 'quantity': 1, 'slug': 'x'}}
        session.save()
        self.assertEqual(self.cart().count, 0)

    def test_product_without_sizes(self):
        plain = self.make('Shoe laces', 200, stock=3)
        self.add(plain, '')
        self.order()
        plain.refresh_from_db()
        self.assertEqual(plain.stock, 2)


class CheckoutTests(ShopTestCase):
    def test_order_takes_stock_and_empties_the_cart(self):
        self.add(self.shoe)
        self.add(self.cheap)
        response = self.order()
        order = Order.objects.get()
        self.assertRedirects(response, reverse('order_confirmation', args=[order.order_number]))
        self.assertEqual((order.total_amount, order.shipping_amount, order.customer_phone), (6000, 0, '9876543210'))
        self.assertEqual(self.shoe.sizes.get(size='8').stock, 1)
        self.shoe.refresh_from_db()
        self.assertEqual(self.shoe.stock, 6)
        self.assertEqual(self.cart().count, 0)

    def test_bad_phone_and_pincode_are_refused(self):
        self.add(self.shoe)
        for bad in [{'customer_phone': '1'}, {'customer_phone': '12345678901234567890'}, {'pincode': 'abc'}, {'pincode': '012345'}]:
            self.assertEqual(self.order(**bad).status_code, 200, bad)
        self.assertFalse(Order.objects.exists())

    def test_customer_is_told_when_the_total_changes(self):
        self.add(self.shoe)
        self.assertContains(self.order(total='1.00'), 'Check the new total')
        self.assertFalse(Order.objects.exists())

    def test_nothing_is_saved_when_one_shoe_sells_out(self):
        from .cart import Cart, CartError
        from .views import _place_order
        self.add(self.cheap)
        self.add(self.shoe)
        request = self.client.get(reverse('cart')).wsgi_request
        cart = Cart(request)
        ProductSize.objects.filter(product=self.shoe, size='8').update(stock=0)  # another customer was faster
        with self.assertRaises(CartError):
            _place_order(Order(), cart)
        self.assertFalse(Order.objects.exists())
        self.assertEqual(self.cheap.sizes.get().stock, 5)

    def test_order_page_is_private(self):
        self.add(self.shoe)
        url = self.order().url
        stranger = Client()
        self.assertNotContains(stranger.get(url), 'MG Road', status_code=403)
        self.assertNotContains(stranger.post(url, {'email': 'wrong@example.com'}), 'MG Road', status_code=403)
        stranger.post(url, {'email': 'ASHA@example.com'})
        self.assertContains(stranger.get(url), 'MG Road')
        self.assertEqual(stranger.get('/order-confirmation/ORD0/').status_code, 403)


class AdminTests(ShopTestCase):
    def setUp(self):
        super().setUp()
        self.staff = Client()
        self.staff.force_login(get_user_model().objects.create_superuser('boss', 'b@example.com', 'x'))

    def test_admin_pages_open(self):
        for model in ['category', 'product', 'order', 'contactmessage', 'heroslide']:
            self.assertEqual(self.staff.get(f'/admin/shop/{model}/').status_code, 200, model)
        self.assertEqual(self.staff.get(f'/admin/shop/product/{self.shoe.id}/change/').status_code, 200)
        self.assertEqual(self.staff.get('/admin/shop/product/add/').status_code, 200)

    def test_cancelling_returns_stock_once(self):
        self.add(self.shoe)
        self.order()
        order = Order.objects.get()
        url = f'/admin/shop/order/{order.id}/change/'
        item = order.items.get()
        data = {k: getattr(order, k) for k in [
            'customer_name', 'customer_email', 'customer_phone', 'address', 'city', 'state', 'pincode',
            'total_amount', 'payment_method']}
        data.update({'payment_status': 'cancelled', 'items-TOTAL_FORMS': 1, 'items-INITIAL_FORMS': 1,
                     'items-0-id': item.id, 'items-0-order': order.id})
        for _ in range(2):
            self.assertEqual(self.staff.post(url, data).status_code, 302)
        order.refresh_from_db()
        self.shoe.refresh_from_db()
        self.assertEqual((order.payment_status, self.shoe.stock), ('cancelled', 7))
        self.assertEqual(self.shoe.sizes.get(size='8').stock, 2)
