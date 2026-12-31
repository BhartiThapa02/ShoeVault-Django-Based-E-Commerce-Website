from django.contrib import admin

from .models import Category, ContactMessage, HeroSlide, Order, OrderItem, Product, ProductImage, ProductSize


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug']
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ['name']


class ProductSizeInline(admin.TabularInline):
    model = ProductSize
    extra = 1


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    verbose_name = 'extra photo'


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'brand', 'category', 'price', 'compare_at_price', 'stock', 'is_active']
    list_filter = ['category', 'brand', 'is_active', 'created_at']
    search_fields = ['name', 'brand', 'description']
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ['price', 'compare_at_price', 'is_active']
    ordering = ['-created_at']
    inlines = [ProductSizeInline, ProductImageInline]

    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'slug', 'brand', 'category', 'description')
        }),
        ('Pricing & Stock', {
            'fields': ('price', 'compare_at_price', 'stock', 'rating')
        }),
        ('Media', {
            'fields': ('image_url',)
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
    )

    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)
        if form.instance.sizes.exists():
            form.instance.refresh_stock()


@admin.register(HeroSlide)
class HeroSlideAdmin(admin.ModelAdmin):
    list_display = ['headline', 'position', 'text_position', 'link', 'is_active']
    list_editable = ['position', 'is_active']
    fieldsets = (
        ('Text', {'fields': ('headline', 'text', 'text_position')}),
        ('Button', {'fields': ('button_label', 'link')}),
        ('Photo', {'fields': ('image_url', 'focus_x', 'focus_y')}),
        ('Status', {'fields': ('position', 'is_active')}),
    )


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['product', 'size', 'quantity', 'price']
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['order_number', 'customer_name', 'customer_email', 'total_amount', 'payment_status', 'created_at']
    list_filter = ['payment_status', 'created_at']
    search_fields = ['order_number', 'customer_name', 'customer_email', 'customer_phone']
    inlines = [OrderItemInline]

    fieldsets = (
        ('Order Information', {
            'fields': ('order_number', 'created_at')
        }),
        ('Customer Details', {
            'fields': ('customer_name', 'customer_email', 'customer_phone')
        }),
        ('Shipping Address', {
            'fields': ('address', 'city', 'state', 'pincode')
        }),
        ('Payment', {
            'fields': ('shipping_amount', 'total_amount', 'payment_method', 'payment_status'),
            'description': 'Setting the status to Cancelled puts the shoes back in stock. It cannot be undone.',
        }),
    )

    def get_readonly_fields(self, request, obj=None):
        fields = ['order_number', 'created_at', 'shipping_amount']
        if obj and obj.payment_status == 'cancelled':
            fields.append('payment_status')
        return fields

    def has_add_permission(self, request):
        return False  # orders come from the checkout, which also handles stock

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        if obj.payment_status == 'cancelled':
            obj.return_stock()


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ['created_at', 'name', 'email', 'subject', 'is_answered']
    list_display_links = ['name']
    list_editable = ['is_answered']
    list_filter = ['is_answered', 'created_at']
    search_fields = ['name', 'email', 'subject', 'message']
    readonly_fields = ['name', 'email', 'subject', 'message', 'created_at']

    def has_add_permission(self, request):
        return False


# Customize admin site headers
admin.site.site_header = 'ShoeVault Admin'
admin.site.site_title = 'ShoeVault Admin Portal'
admin.site.index_title = 'Welcome to ShoeVault Administration'
