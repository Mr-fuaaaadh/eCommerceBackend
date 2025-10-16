from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Product, ProductVariant, ProductImage, VariantImage, Category, Brand
from .serializers import ProductSerializer, ProductCreateUpdateSerializer, ProductVariantSerializer
from apps.users.permissions import IsAdmin, IsVendor

# ---------------- Product ViewSet ----------------
class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return ProductCreateUpdateSerializer
        return ProductSerializer

    def get_permissions(self):
        user = self.request.user
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            if user.role == 'admin':
                permission_classes = [IsAdmin]
            elif user.role == 'vendor':
                permission_classes = [IsVendor]
            else:
                permission_classes = [permissions.IsAdminUser]  # deny
        else:
            permission_classes = [permissions.IsAuthenticatedOrReadOnly]
        return [p() for p in permission_classes]

    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return Product.objects.all()
        elif user.role == 'vendor':
            return Product.objects.filter(vendor=user.vendor)
        return Product.objects.filter(status='published')

    # Optional: Vendor / Admin can toggle status
    @action(detail=True, methods=['post'], permission_classes=[IsAdmin])
    def set_status(self, request, pk=None):
        product = self.get_object()
        status = request.data.get('status')
        if status not in dict(Product.STATUS_CHOICES):
            return Response({"detail": "Invalid status"}, status=400)
        product.status = status
        product.save()
        return Response({"detail": f"Product status set to {status}"})


# ---------------- Variant ViewSet ----------------
class ProductVariantViewSet(viewsets.ModelViewSet):
    queryset = ProductVariant.objects.all()
    serializer_class = ProductVariantSerializer

    def get_permissions(self):
        user = self.request.user
        if user.role == 'admin':
            return [IsAdmin()]
        elif user.role == 'vendor':
            return [IsVendor()]
        return [permissions.IsAdminUser()]  # deny

    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return ProductVariant.objects.all()
        elif user.role == 'vendor':
            return ProductVariant.objects.filter(product__vendor=user.vendor)
        return ProductVariant.objects.none()
