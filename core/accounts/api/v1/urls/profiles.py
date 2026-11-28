from django.urls import path
from .. import views

urlpatterns = [
    path("", views.ProfileApiView.as_view(), name="my-profile"),
    path("my-rooms/", views.MyRoomsApiView.as_view(), name="my-rooms"),
    path("my-bookings/", views.MyBookingsApiView.as_view(), name="my-bookings"),
    
]
