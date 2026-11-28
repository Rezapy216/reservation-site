from django.urls import path, include
from accounts.views import (
    RegistrationView, 
    ProfileView, 
    AccountVerifyView,
    MyBookingsView,
    MyRoomsView,
)

app_name= 'accounts'
urlpatterns = [
    path("", include("django.contrib.auth.urls")),
    path("api/v1/", include("accounts.api.v1.urls")),
    path("register/", RegistrationView.as_view(), name='register'),
    path("verify/", AccountVerifyView.as_view(), name="verify"),
    path('my-profile/', ProfileView.as_view(), name='my-profile'),
    path('my-bookings/', MyBookingsView.as_view(), name='my-bookings'),
    path('my-rooms/', MyRoomsView.as_view(), name='my-rooms')
    
]
