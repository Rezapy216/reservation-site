from django.contrib.auth import get_user_model

from rest_framework import permissions, generics
from rest_framework.viewsets import ModelViewSet

from rooms.models import Room 
from rooms.api.v1.serializers import RoomSerializer
from bookings.models import Booking
from bookings.api.v1.serializers import BookingSerializer

from ..serializers import ProfileSerializer

User = get_user_model()


class ProfileApiView(generics.RetrieveUpdateAPIView):
    serializer_class = ProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    queryset = User.objects.all()

    def get_object(self):
        user = self.request.user
        return user


class MyRoomsApiView(generics.ListAPIView):
    serializer_class = RoomSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        
        return Room.objects.filter(owner=self.request.user)\
            .prefetch_related("bookings", "amenities")


class MyBookingsApiView(generics.ListAPIView):
    serializer_class = BookingSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        
        return Booking.objects.filter(guest=self.request.user)\
            .select_related('room')
