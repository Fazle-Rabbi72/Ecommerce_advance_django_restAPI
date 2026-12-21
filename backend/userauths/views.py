from django.shortcuts import render
from rest_framework.response import Response
from rest_framework import status

from urllib.parse import urlparse
from django.core.mail import EmailMultiAlternatives
from django.conf import settings
from rest_framework.exceptions import NotFound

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
    
class PasswordRestEmailVerify(generics.RetrieveAPIView):
    permission_classes = (AllowAny,)
    serializer_class = UserSerializer
    throttle_scope = 'password_reset'

    def get_object(self):
        email = self.kwargs['email'].strip()
        user = User.objects.filter(email__iexact=email).first()
        if not user:
            raise NotFound("No account found with this email address.")

        user.otp = generate_numeric_otp()
        uidb64 = user.pk

        refresh = RefreshToken.for_user(user)
        reset_token = str(refresh.access_token)
        user.save(update_fields=['otp'])

        frontend_url = None
        origin = self.request.headers.get('Origin') or self.request.headers.get('Referer')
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
        msg.send(fail_silently=False)

        return user

class PasswordChangeView(generics.CreateAPIView):
    permission_classes = (AllowAny,)
    serializer_class = UserSerializer
    throttle_scope='password_change'
    
    def create(self, request, *args, **kwargs):
        payload = request.data
        
        otp = payload['otp']
        uidb64 = payload['uidb64']
        reset_token = payload['reset_token']
        password = payload['password']


        user = User.objects.get(id=uidb64, otp=otp)
        if user:
            user.set_password(password)
            user.otp = ""
            user.reset_token = ""
            user.save()

            
            return Response( {"message": "Password Changed Successfully"}, status=status.HTTP_201_CREATED)
        else:
            return Response( {"message": "An Error Occured"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class ProfileView(generics.RetrieveAPIView):
    serializer_class=ProfileSerializer
    permission_classes=[AllowAny]
    
    def get_object(self):
        user_id=self.kwargs['user_id']
        
        user=User.objects.get(id=user_id)
        profile=Profile.objects.get(user=user)
        return profile
        