from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    MedicineViewSet, DoctorViewSet, AppointmentViewSet, RecentSalesViewSet,
    register, login, logout, send_otp, verify_otp, create_appointment
)

router = DefaultRouter()
router.register(r'medicines', MedicineViewSet)
router.register(r'doctors', DoctorViewSet)
router.register(r'appointments', AppointmentViewSet)
router.register(r'sales-feed', RecentSalesViewSet)

urlpatterns = [
    # Authentication endpoints
    path('register/', register, name='register'),
    path('login/', login, name='login'),
    path('logout/', logout, name='logout'),
    # OTP endpoints
    path('send-otp/', send_otp, name='send_otp'),
    path('verify-otp/', verify_otp, name='verify_otp'),
    path('create-appointment/', create_appointment, name='create_appointment'),
    # This includes all the routes registered above
    path('', include(router.urls)),
]