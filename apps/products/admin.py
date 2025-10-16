# apps/products/admin.py

from django.contrib import admin
from django.utils.html import format_html

# Import all your models
from .models import (
    Category,
    Brand,
    Attribute,
    AttributeValue,
    Product,
    ProductImage,
    ProductVariant,
    VariantImage
)

# Import django-import-export
from import_export import resources
from import_export.admin import ImportExportModelAdmin


# ------------------------------
# RESOURCE CLASSES FOR BULK IMPORT/EXPORT
# ------------------------------

class CategoryResource(resources.ModelResource):
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'parent', 'is_active', 'created_at']


class BrandResource(resources.ModelResource):
    class Meta:
        model = Brand
        fields = ['id', 'name', 'slug', 'is_active']


class ProductResource(resources.ModelResource):
    class Meta:
        model = Product
        fields = [
            'id', 'vendor__id', 'title', 'slug', 'description', 
            'category__name', 'brand__name', 'base_price', 'sale_price',
            'sku', 'stock_quantity', 'min_order_quantity', 'max_order_quantity',
            'status', 'has_variants', 'is_featured', 'seo_title', 'seo_description'
        ]
        import_id_fields = ['sku']


class ProductVariantResource(resources.ModelResource):
    class Meta:
        model = ProductVariant
        fields = ['id', 'product__sku', 'sku', 'size', 'color', 'material', 'price_adjustment', 'stock_quantity', 'is_active']
        import_id_fields = ['sku']


# ------------------------------
# CATEGORY ADMIN
# ------------------------------
@admin.register(Category)
class CategoryAdmin(ImportExportModelAdmin):
    resource_class = CategoryResource
    list_display = ['name', 'parent', 'is_active', 'created_at']
    prepopulated_fields = {"slug": ("name",)}
    list_filter = ['is_active', 'parent']
    search_fields = ['name', 'description']


# ------------------------------
# BRAND ADMIN
# ------------------------------
@admin.register(Brand)
class BrandAdmin(ImportExportModelAdmin):
    resource_class = BrandResource
    list_display = ['name', 'is_active']
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ['name', 'description']


# ------------------------------
# RESOURCE FOR ATTRIBUTE VALUE
# ------------------------------
class AttributeValueResource(resources.ModelResource):
    class Meta:
        model = AttributeValue
        fields = ['id', 'attribute__name', 'value', 'is_active']

# ------------------------------
# INLINE FOR ATTRIBUTE VALUE
# ------------------------------
class AttributeValueInline(admin.TabularInline):
    model = AttributeValue
    extra = 1
    readonly_fields = []  # you can add preview fields if needed

# ------------------------------
# ATTRIBUTE ADMIN
# ------------------------------
class AttributeResource(resources.ModelResource):
    class Meta:
        model = Attribute
        fields = ['id', 'name', 'slug']

@admin.register(Attribute)
class AttributeAdmin(ImportExportModelAdmin):
    resource_class = AttributeResource
    list_display = ['name', 'slug']
    prepopulated_fields = {"slug": ("name",)}
    inlines = [AttributeValueInline]


# ------------------------------
# PRODUCT IMAGE INLINE
# ------------------------------
class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    readonly_fields = ['image_preview']

    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="height:50px;" />', obj.image.url)
        return "-"
    image_preview.short_description = "Preview"


# ------------------------------
# VARIANT IMAGE INLINE
# ------------------------------
class VariantImageInline(admin.TabularInline):
    model = VariantImage
    extra = 1
    readonly_fields = ['image_preview']

    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="height:50px;" />', obj.image.url)
        return "-"
    image_preview.short_description = "Preview"


# ------------------------------
# PRODUCT VARIANT INLINE
# ------------------------------
class ProductVariantInline(admin.TabularInline):
    model = ProductVariant
    extra = 1
    show_change_link = True
    readonly_fields = ['display_attributes']

    def display_attributes(self, obj):
        return ", ".join([str(av.value) for av in obj.attributes.all()])
    display_attributes.short_description = "Attributes"


# ------------------------------
# PRODUCT ADMIN
# ------------------------------
@admin.register(Product)
class ProductAdmin(ImportExportModelAdmin):
    resource_class = ProductResource
    list_display = ['title', 'vendor', 'category', 'brand', 'status', 'has_variants', 'stock_quantity', 'created_at']
    list_filter = ['status', 'has_variants', 'category', 'brand']
    search_fields = ['title', 'sku', 'description']
    prepopulated_fields = {"slug": ("title",)}
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']

    inlines = [ProductImageInline, ProductVariantInline]

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if hasattr(request.user, 'role') and request.user.role == 'vendor':
            return qs.filter(vendor=request.user.vendor)
        return qs


# ------------------------------
# PRODUCT VARIANT ADMIN
# ------------------------------
@admin.register(ProductVariant)
class ProductVariantAdmin(ImportExportModelAdmin):
    resource_class = ProductVariantResource
    list_display = ['product', 'sku', 'stock_quantity', 'is_active']
    list_filter = ['is_active', 'product']
    search_fields = ['sku', 'product__title']
    inlines = [VariantImageInline]

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if hasattr(request.user, 'role') and request.user.role == 'vendor':
            return qs.filter(product__vendor=request.user.vendor)
        return qs
