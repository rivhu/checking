from django.shortcuts import render
from rest_framework import viewsets, filters, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from django.utils import timezone
from datetime import timedelta
import random
import string

from .models import Medicine, Doctor, Appointment, SaleRecord, OTP
from .serializers import *

# ========== OTP Functions ==========
def generate_otp():
    """Generate a random 6-digit OTP"""
    return ''.join(random.choices(string.digits, k=6))

def send_otp_to_phone(phone_number, otp_code):
    """
    Send OTP to phone number.
    In production, integrate with Twilio, AWS SNS, or similar service.
    For now, we'll log it to console.
    """
    print(f"\n{'='*50}")
    print(f"OTP SENT TO: {phone_number}")
    print(f"OTP CODE: {otp_code}")
    print(f"{'='*50}\n")
    # For development/testing, return the OTP in response
    return True

# ========== OTP API Endpoints ==========
@api_view(['POST'])
@permission_classes([AllowAny])
def send_otp(request):
    """Generate and send OTP to phone number"""
    phone_number = request.data.get('phone_number', '').strip()
    
    if not phone_number:
        return Response(
            {'error': 'Phone number is required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Validate phone number format (basic validation)
    if not phone_number.isdigit() or len(phone_number) < 10:
        return Response(
            {'error': 'Invalid phone number format'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Delete previous OTPs for this phone number
    OTP.objects.filter(phone_number=phone_number).delete()
    
    # Generate OTP
    otp_code = generate_otp()
    expires_at = timezone.now() + timedelta(minutes=10)
    
    # Create OTP record
    otp = OTP.objects.create(
        phone_number=phone_number,
        otp_code=otp_code,
        expires_at=expires_at
    )
    
    # Send OTP (Mock implementation - logs to console)
    send_otp_to_phone(phone_number, otp_code)
    
    return Response({
        'message': f'OTP sent to {phone_number}',
        'phone_number': phone_number,
        'otp_for_testing': otp_code  # Remove this in production!
    }, status=status.HTTP_200_OK)

@api_view(['POST'])
@permission_classes([AllowAny])
def verify_otp(request):
    """Verify OTP for phone number"""
    phone_number = request.data.get('phone_number', '').strip()
    otp_code = request.data.get('otp_code', '').strip()
    
    if not phone_number or not otp_code:
        return Response(
            {'error': 'Phone number and OTP are required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Find the OTP record
    try:
        otp = OTP.objects.get(phone_number=phone_number, otp_code=otp_code)
    except OTP.DoesNotExist:
        return Response(
            {'error': 'Invalid OTP'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Check if OTP is expired
    if timezone.now() > otp.expires_at:
        otp.delete()
        return Response(
            {'error': 'OTP has expired'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Mark OTP as verified
    otp.is_verified = True
    otp.save()
    
    return Response({
        'message': 'OTP verified successfully',
        'phone_number': phone_number,
        'is_verified': True
    }, status=status.HTTP_200_OK)

@api_view(['POST'])
@permission_classes([AllowAny])
def create_appointment(request):
    """Create appointment with OTP-verified phone number"""
    phone_number = request.data.get('phone_number', '').strip()
    customer_name = request.data.get('customer_name', '').strip()
    doctor_id = request.data.get('doctor')
    appointment_date = request.data.get('date')
    
    # Validate required fields
    if not all([phone_number, customer_name, doctor_id, appointment_date]):
        return Response(
            {'error': 'All fields are required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Check if OTP is verified
    try:
        otp = OTP.objects.get(phone_number=phone_number, is_verified=True)
    except OTP.DoesNotExist:
        return Response(
            {'error': 'Phone number not verified. Please verify OTP first.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Verify doctor exists
    try:
        doctor = Doctor.objects.get(id=doctor_id)
    except Doctor.DoesNotExist:
        return Response(
            {'error': 'Doctor not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Create appointment
    appointment = Appointment.objects.create(
        doctor=doctor,
        customer_name=customer_name,
        phone_number=phone_number,
        date=appointment_date,
        is_verified=True
    )
    
    # Mark OTP as used by deleting it
    otp.delete()
    
    serializer = AppointmentSerializer(appointment)
    return Response({
        'message': 'Appointment booked successfully',
        'appointment': serializer.data
    }, status=status.HTTP_201_CREATED)

# ========== Authentication Views ==========
@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    """Register a new admin user"""
    username = request.data.get('username')
    password = request.data.get('password')
    
    if not username or not password:
        return Response(
            {'error': 'Username and password are required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    if User.objects.filter(username=username).exists():
        return Response(
            {'error': 'Username already exists'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    user = User.objects.create_user(username=username, password=password)
    token = Token.objects.create(user=user)
    
    return Response({
        'token': token.key,
        'username': user.username
    }, status=status.HTTP_201_CREATED)

@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    """Login an admin user"""
    username = request.data.get('username')
    password = request.data.get('password')
    
    if not username or not password:
        return Response(
            {'error': 'Username and password are required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    user = authenticate(username=username, password=password)
    
    if not user:
        return Response(
            {'error': 'Invalid credentials'},
            status=status.HTTP_401_UNAUTHORIZED
        )
    
    token, created = Token.objects.get_or_create(user=user)
    
    return Response({
        'token': token.key,
        'username': user.username
    })

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout(request):
    """Logout an admin user"""
    request.user.auth_token.delete()
    return Response({'message': 'Logged out successfully'})

# ========== API ViewSets with Authentication ==========
class MedicineViewSet(viewsets.ModelViewSet):
    queryset = Medicine.objects.all()
    serializer_class = MedicineSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['name']
    
    def get_permissions(self):
        # Allow anyone to list/retrieve
        if self.action in ['list', 'retrieve']:
            return [AllowAny()]
        # Require authentication for create/update/delete
        return [IsAuthenticated()]

class DoctorViewSet(viewsets.ModelViewSet):
    queryset = Doctor.objects.all()
    serializer_class = DoctorSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'specialty']
    
    def get_permissions(self):
        # Allow anyone to list/retrieve
        if self.action in ['list', 'retrieve']:
            return [AllowAny()]
        # Require authentication for create/update/delete
        return [IsAuthenticated()]

class AppointmentViewSet(viewsets.ModelViewSet):
    queryset = Appointment.objects.all()
    serializer_class = AppointmentSerializer
    
    def get_permissions(self):
        # Allow anyone to list/retrieve
        if self.action in ['list', 'retrieve']:
            return [AllowAny()]
        # Require authentication for create/update/delete
        return [IsAuthenticated()]

class RecentSalesViewSet(viewsets.ReadOnlyModelViewSet):
    # This provides the "Live Update" data feed
    queryset = SaleRecord.objects.all()[:10] 
    serializer_class = SaleRecordSerializer
    permission_classes = [AllowAny]
