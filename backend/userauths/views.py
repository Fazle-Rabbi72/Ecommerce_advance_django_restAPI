from django.shortcuts import render
from rest_framework.response import Response
from rest_framework import status

from urllib.parse import urlparse, unquote
from django.core.mail import EmailMultiAlternatives
from django.conf import settings
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework.exceptions import NotFound, APIException
from rest_framework.parsers import JSONParser, FormParser, MultiPartParser
from rest_framework.views import APIView

# Create your views here.
from userauths.models import User,Profile
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated,AllowAny
from rest_framework_simplejwt.tokens import RefreshToken

from userauths.serializer import RegisterSerializer,MyTokenObtainPairSerializer,UserSerializer,ProfileSerializer

import shortuuid
import random


class MyTokenObtainPairView(TokenObtainPairView):
    serializer_class = MyTokenObtainPairSerializer
    


class RegisterView(generics.CreateAPIView):
    queryset=User.objects.all()
    permission_classes=(AllowAny,)
    serializer_class=RegisterSerializer

def generate_numeric_otp(length=7):
        # Generate a random 7-digit OTP
        otp = ''.join([str(random.randint(0, 9)) for _ in range(length)])
        return otp
    
def _send_password_reset_email(request, raw_email: str):
    clean_email = unquote(str(raw_email or "")).strip()
    if not clean_email:
        raise NotFound("Please provide a valid email address.")

    user = User.objects.filter(email__iexact=clean_email).first()
    if not user:
        raise NotFound("No account found with this email address.")

    user.otp = generate_numeric_otp()
    uidb64 = user.pk

    refresh = RefreshToken.for_user(user)
    reset_token = str(refresh.access_token)
    user.save(update_fields=['otp'])

    frontend_url = request.data.get('frontend_url') if hasattr(request, 'data') and isinstance(request.data, dict) else None
    if not frontend_url:
        origin = request.headers.get('Origin') or request.headers.get('Referer')
        if origin:
            parsed = urlparse(origin)
            if parsed.netloc:
                frontend_url = f"{parsed.scheme}://{parsed.netloc}"
    if not frontend_url:
        frontend_url = getattr(settings, 'FRONTEND_SITE_URL', 'http://localhost:5173')
    frontend_url = str(frontend_url).rstrip('/')

    reset_link = (
        f"{frontend_url}/create-new-password"
        f"?otp={user.otp}&uidb64={uidb64}&reset_token={reset_token}"
    )

    subject = "Reset Your AxuraShop Password"
    text_body = (
        f"Hi {user.full_name or user.username},\n\n"
        f"We received a request to reset your AxuraShop account password.\n"
        f"Click the link below to set a new password:\n{reset_link}\n\n"
        f"If you did not request this, you can safely ignore this email.\n\n"
        f"— AxuraShop Team"
    )
    html_body = (
        f"<div style='font-family:Inter,Arial,sans-serif;max-width:560px;margin:0 auto;padding:28px;"
        f"background:#ffffff;border:1px solid #e2e8f0;border-radius:16px;color:#0f172a;'>"
        f"<h2 style='margin:0 0 12px;color:#4f46e5;font-size:20px;'>AxuraShop Password Reset</h2>"
        f"<p style='font-size:14px;line-height:1.6;color:#334155;'>Hi <strong>{user.full_name or user.username}</strong>,</p>"
        f"<p style='font-size:14px;line-height:1.6;color:#334155;'>Click the button below to create a new password for your AxuraShop account:</p>"
        f"<p style='margin:24px 0;'>"
        f"<a href='{reset_link}' style='display:inline-block;padding:12px 24px;background:#4f46e5;color:#ffffff;"
        f"text-decoration:none;border-radius:10px;font-weight:700;font-size:14px;'>Reset My Password</a>"
        f"</p>"
        f"<p style='font-size:12px;color:#64748b;word-break:break-all;'>Or copy this link: {reset_link}</p>"
        f"<hr style='border:none;border-top:1px solid #f1f5f9;margin:20px 0;'/>"
        f"<p style='font-size:12px;color:#94a3b8;margin:0;'>If you didn't request a password reset, you can safely ignore this email.</p>"
        f"</div>"
    )

    msg = EmailMultiAlternatives(
        subject=subject,
        body=text_body,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[user.email],
    )
    msg.attach_alternative(html_body, "text/html")
    try:
        msg.send(fail_silently=False)
    except Exception as exc:
        err_str = str(exc)
        print("Password reset email dispatch error:", err_str)
        if "transactional.email" in err_str or "permission_denied" in err_str:
            detail_msg = "Email service API key does not have 'Transactional emails' permission enabled in Brevo."
        elif "unrecognised IP" in err_str or "unauthorized IP" in err_str.lower():
            detail_msg = "Brevo blocked the server IP. Disable IP restriction in Brevo -> Security -> Authorized IPs."
        elif "sender" in err_str.lower() and ("invalid" in err_str.lower() or "not valid" in err_str.lower()):
            detail_msg = "Sender email is not verified in Brevo -> Senders & IP -> Senders."
        else:
            detail_msg = "Email service could not send the reset link right now. Please check Brevo API configuration."
        err = APIException(detail={"message": detail_msg})
        err.status_code = status.HTTP_502_BAD_GATEWAY
        raise err
    return user


class PasswordRestEmailVerify(generics.RetrieveAPIView):
    permission_classes = (AllowAny,)
    serializer_class = UserSerializer
    throttle_scope = 'password_reset'

    def get_object(self):
        raw_email = self.kwargs.get('email', '')
        return _send_password_reset_email(self.request, raw_email)

    def post(self, request, *args, **kwargs):
        raw_email = request.data.get('email') or kwargs.get('email', '')
        _send_password_reset_email(request, raw_email)
        return Response(
            {"message": "Password reset instructions sent to your email."},
            status=status.HTTP_200_OK,
        )


class PasswordChangeView(generics.CreateAPIView):
    permission_classes = (AllowAny,)
    serializer_class = UserSerializer
    throttle_scope = 'password_change'

    def create(self, request, *args, **kwargs):
        payload = request.data
        otp = str(payload.get('otp', '')).strip()
        uidb64 = payload.get('uidb64')
        password = payload.get('password', '')

        if not otp or not uidb64 or not password:
            return Response(
                {"message": "Invalid or incomplete password reset request."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user = User.objects.filter(id=uidb64, otp=otp).first()
        if not user:
            return Response(
                {"message": "This password reset link is invalid or has already been used."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            validate_password(password, user=user)
        except DjangoValidationError as exc:
            return Response(
                {"message": " ".join(exc.messages)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user.set_password(password)
        user.otp = ""
        user.save(update_fields=['password', 'otp'])
        return Response({"message": "Password Changed Successfully"}, status=status.HTTP_201_CREATED)


class AccountPasswordUpdateView(APIView):
    """Allow an authenticated user to change their password directly from My Profile."""
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        user = request.user
        current_password = request.data.get("current_password", "")
        new_password = request.data.get("new_password", "")
        confirm_password = request.data.get("confirm_password", "")

        if not current_password or not new_password:
            return Response(
                {"message": "Current password and new password are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if confirm_password and new_password != confirm_password:
            return Response(
                {"message": "New passwords do not match."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not user.check_password(current_password):
            return Response(
                {"message": "Your current password is incorrect."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if current_password == new_password:
            return Response(
                {"message": "New password must be different from your current password."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            validate_password(new_password, user=user)
        except DjangoValidationError as exc:
            return Response(
                {"message": " ".join(exc.messages)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user.set_password(new_password)
        user.save(update_fields=["password"])
        return Response(
            {"message": "Your password has been updated successfully."},
            status=status.HTTP_200_OK,
        )


class ProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = ProfileSerializer
    permission_classes = [AllowAny]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_object(self):
        user_id = self.kwargs['user_id']
        user = User.objects.filter(id=user_id).first()
        if not user:
            raise NotFound("User not found.")
        profile, _ = Profile.objects.get_or_create(user=user)
        return profile

    def update(self, request, *args, **kwargs):
        profile = self.get_object()
        user = profile.user
        data = request.data

        if "full_name" in data and data.get("full_name") is not None:
            full_name = str(data.get("full_name")).strip()
            if full_name:
                profile.full_name = full_name
                user.full_name = full_name

        if "phone" in data and data.get("phone") is not None:
            user.phone = str(data.get("phone")).strip()

        for field in ("about", "gender", "country", "state", "city", "address"):
            if field in data and data.get(field) is not None:
                setattr(profile, field, str(data.get(field)).strip())

        if "image" in request.FILES:
            profile.image = request.FILES["image"]

        user.save()
        profile.save()
        return Response(ProfileSerializer(profile).data, status=status.HTTP_200_OK)
        