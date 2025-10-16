from rest_framework import serializers
from .models import (
    Category, Brand, Attribute, AttributeValue,
    Product, ProductImage, ProductVariant, VariantImage
)
from apps.users.permissions import IsAdmin, IsVendor

# ---------------- Category ----------------
class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'


# ---------------- Brand ----------------
class BrandSerializer(serializers.ModelSerializer):
    class Meta:
        model = Brand
        fields = '__all__'


# ---------------- Attribute & Value ----------------
class AttributeValueSerializer(serializers.ModelSerializer):
    class Meta:
        model = AttributeValue
        fields = ['id', 'attribute', 'value']

class AttributeSerializer(serializers.ModelSerializer):
    values = AttributeValueSerializer(many=True, read_only=True)
    
    class Meta:
        model = Attribute
        fields = ['id', 'name', 'slug', 'values']


# ---------------- Variant Images ----------------
class VariantImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = VariantImage
        fields = ['id', 'image', 'alt_text', 'is_primary', 'order']


# ---------------- Product Variant ----------------
class ProductVariantSerializer(serializers.ModelSerializer):
    attributes = AttributeValueSerializer(many=True, read_only=True)
    images = VariantImageSerializer(many=True, read_only=True)

    class Meta:
        model = ProductVariant
        fields = [
            'id', 'sku', 'price_adjustment', 'stock_quantity',
            'is_active', 'attributes', 'images'
        ]


# ---------------- Product Images ----------------
class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ['id', 'image', 'alt_text', 'is_primary', 'order']


# ---------------- Product ----------------
class ProductSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    brand = BrandSerializer(read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)
    variants = ProductVariantSerializer(many=True, read_only=True)

    class Meta:
        model = Product
        fields = [
            'id', 'vendor', 'title', 'slug', 'description', 'category', 'brand',
            'base_price', 'sale_price', 'sku', 'stock_quantity', 'has_variants',
            'status', 'is_featured', 'seo_title', 'seo_description',
            'images', 'variants'
        ]


# ---------------- Product Create/Update Serializer ----------------
class ProductCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = [
            'vendor', 'title', 'description', 'category', 'brand',
            'base_price', 'sale_price', 'sku', 'stock_quantity',
            'has_variants', 'status', 'is_featured',
            'seo_title', 'seo_description'
        ]
