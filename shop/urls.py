from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('home/', views.home, name='home_alt'),  # Alternative home URL
    path('shop/', views.shop_view, name='shop'),  # Dedicated shop page
    path('about-us/', views.about_us, name='about_us'),
    path('contact/', views.contact, name='contact'),
    path('shipping-info/', views.shipping_info, name='shipping_info'),
    path('returns/', views.returns, name='returns'),
    path('faq/', views.faq, name='faq'),
    path('product/<slug:slug>/', views.product_detail, name='product_detail'),
    path('cart/', views.cart_view, name='cart'),
    path('add-to-cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('update-cart/<int:product_id>/', views.update_cart, name='update_cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('order-confirmation/<str:order_number>/', views.order_confirmation, name='order_confirmation'),
    path('api/sync-cart/', views.sync_cart, name='sync_cart'),
]