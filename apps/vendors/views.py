from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Vendor
from .serializers import VendorSerializer
from apps.users.permissions import IsAdmin, IsVendor, IsOwnerOrAdmin


class VendorViewSet(viewsets.ModelViewSet):
    """
    Vendor Management API
    - Admin: Full access
    - Vendor: Can create and view own vendors
    - Customer: No access
    """
    queryset = Vendor.objects.all()
    serializer_class = VendorSerializer

    def get_permissions(self):
        """
        Assign permission classes based on the current action.
        """
        if self.action in ['create']:
            permission_classes = [IsVendor]
        elif self.action in ['update', 'partial_update', 'destroy']:
            permission_classes = [IsOwnerOrAdmin]
        elif self.action in ['list', 'retrieve']:
            permission_classes = [permissions.IsAuthenticated]
        else:
            permission_classes = [permissions.IsAuthenticated]
        return [p() for p in permission_classes]

    def get_queryset(self):
        """
        Limit vendors visible to the requesting user based on their role.
        """
        user = self.request.user
        if not user.is_authenticated:
            return Vendor.objects.none()

        if user.role == "admin":
            return Vendor.objects.all()
        elif user.role == "vendor":
            return Vendor.objects.filter(user=user)
        else:
            # Customers cannot access vendor data
            return Vendor.objects.none()

    def perform_create(self, serializer):
        """
        Automatically assign the logged-in vendor to the vendor record.
        """
        user = self.request.user
        if user.role != "vendor":
            return Response(
                {"detail": "Only vendors can create vendor entries."},
                status=status.HTTP_403_FORBIDDEN,
            )
        serializer.save(user=user)

    @action(detail=True, methods=['post'], permission_classes=[IsAdmin])
    def set_status(self, request, pk=None):
        """
        Custom admin-only action to change a vendor's status.
        Example: POST /api/vendors/{id}/set_status/
        Body: { "status": "approved" }
        """
        vendor = self.get_object()
        status_choice = request.data.get('status')

        if status_choice not in dict(Vendor.STATUS_CHOICES):
            return Response(
                {"detail": "Invalid status."},
                status=status.HTTP_400_BAD_REQUEST
            )

        vendor.status = status_choice
        vendor.save()
        return Response(
            {"detail": f"Vendor status updated to '{status_choice}'."},
            status=status.HTTP_200_OK
        )
