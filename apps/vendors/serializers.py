from rest_framework import serializers
from .models import Vendor

class VendorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vendor
        fields = "__all__"
        read_only_fields = ['user', 'rating', 'total_sales', 'status', 'created_at', 'updated_at']
