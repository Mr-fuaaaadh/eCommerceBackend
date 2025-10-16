from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.contrib.auth.tokens import default_token_generator

from .models import User
from .serializers import (
    UserSerializer,
    ChangePasswordSerializer,
    ForgotPasswordSerializer,
    ResetPasswordSerializer,
)
from .permissions import IsAdmin, IsVendor, IsCustomer, ReadOnly
from .utils import send_verification_email, send_reset_email


class UserViewSet(viewsets.ModelViewSet):
    """
    Handles user management, authentication, and account utilities.
    - Admin: Full access
    - Vendor: Restricted access
    - Customer: Self-service only
    """
    queryset = User.objects.all()
    serializer_class = UserSerializer

    def get_permissions(self):
        """
        Dynamically assign permissions based on the current action.
        """
        if self.action in ["list", "destroy", "create"]:
            permission_classes = [IsAdmin]

        elif self.action in ["update", "partial_update"]:
            role = getattr(self.request.user, "role", None)
            if role == "admin":
                permission_classes = [IsAdmin]
            elif role == "vendor":
                permission_classes = [IsVendor]
            else:
                permission_classes = [IsCustomer]

        elif self.action in ["retrieve", "change_password", "forgot_password", "reset_password", "verify_email"]:
            # Public or authenticated actions
            permission_classes = [permissions.AllowAny]

        else:
            permission_classes = [ReadOnly]

        return [p() for p in permission_classes]

    def get_queryset(self):
        """
        Restrict data visibility by user role.
        """
        user = self.request.user
        if not user.is_authenticated:
            return User.objects.none()

        if user.role == "admin":
            return User.objects.all()
        return User.objects.filter(id=user.id)

    # ------------------------- Profile -------------------------
    @action(detail=False, methods=["get"], url_path="me", permission_classes=[permissions.IsAuthenticated])
    def me(self, request):
        """Return the logged-in user's profile."""
        serializer = self.get_serializer(request.user)
        return Response(serializer.data, status=status.HTTP_200_OK)

    # ------------------------- Change Password -------------------------
    @action(detail=False, methods=["post"], url_path="change-password", permission_classes=[permissions.IsAuthenticated])
    def change_password(self, request):
        """Change the current user's password."""
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = request.user
        if not user.check_password(serializer.validated_data["old_password"]):
            return Response({"old_password": "Incorrect password"}, status=status.HTTP_400_BAD_REQUEST)

        user.set_password(serializer.validated_data["new_password"])
        user.save()
        return Response({"detail": "Password updated successfully"}, status=status.HTTP_200_OK)

    # ------------------------- Forgot Password -------------------------
    @action(detail=False, methods=["post"], url_path="forgot-password", permission_classes=[permissions.AllowAny])
    def forgot_password(self, request):
        """Send password reset email."""
        serializer = ForgotPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            user = User.objects.get(email=serializer.validated_data["email"])
        except User.DoesNotExist:
            return Response({"detail": "User not found"}, status=status.HTTP_400_BAD_REQUEST)

        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)

        # For local testing
        print(f"Reset link: http://localhost:8000/api/users/reset-password/?uid={uid}&token={token}")

        send_reset_email(user, uid, token)
        return Response({"detail": "Password reset email sent"}, status=status.HTTP_200_OK)

    # ------------------------- Reset Password -------------------------
    @action(detail=False, methods=["post"], url_path="reset-password", permission_classes=[permissions.AllowAny])
    def reset_password(self, request):
        """Verify reset token and set a new password."""
        serializer = ResetPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            uid = force_str(urlsafe_base64_decode(serializer.validated_data["uid"]))
            user = User.objects.get(pk=uid)
        except (TypeError, ValueError, User.DoesNotExist):
            return Response({"detail": "Invalid link"}, status=status.HTTP_400_BAD_REQUEST)

        if not default_token_generator.check_token(user, serializer.validated_data["token"]):
            return Response({"detail": "Invalid or expired token"}, status=status.HTTP_400_BAD_REQUEST)

        user.set_password(serializer.validated_data["new_password"])
        user.save()
        return Response({"detail": "Password reset successful"}, status=status.HTTP_200_OK)

    # ------------------------- Email Verification -------------------------
    @action(detail=False, methods=["get"], url_path="verify-email/(?P<uid>[^/.]+)/(?P<token>[^/.]+)", permission_classes=[permissions.AllowAny])
    def verify_email(self, request, uid=None, token=None):
        """Verify user's email address."""
        try:
            uid = force_str(urlsafe_base64_decode(uid))
            user = User.objects.get(pk=uid)
        except (TypeError, ValueError, User.DoesNotExist):
            return Response({"detail": "Invalid verification link"}, status=status.HTTP_400_BAD_REQUEST)

        if not default_token_generator.check_token(user, token):
            return Response({"detail": "Invalid or expired token"}, status=status.HTTP_400_BAD_REQUEST)

        user.email_verified = True
        user.save()
        return Response({"detail": "Email verified successfully"}, status=status.HTTP_200_OK)
