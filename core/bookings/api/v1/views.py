from rest_framework import viewsets, mixins, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action

from drf_yasg.utils import swagger_auto_schema

from django.db.models import Q
from django_filters.rest_framework import DjangoFilterBackend
from django.shortcuts import get_object_or_404
from django.db import transaction

from .serializers import BookingSerializer, BookingCreateSerializer #CancelBookingSerializer 
from .permissions import IsAdmin, IsBookingGuest, IsRoomOwner
from .paginations import DefaultPagination
from .filters import BookingFilter
from ...models import Booking


class BookingModelViewSet(
    viewsets.GenericViewSet, # POST /bookings/
    mixins.RetrieveModelMixin, # GET /bookings/{id}
    mixins.ListModelMixin, # GET /bookings/
    mixins.CreateModelMixin,
):
    queryset = Booking.objects.select_related("room", "guest", "room__owner")
    pagination_class = DefaultPagination
    permission_classes = [IsAuthenticated, (IsAdmin | IsBookingGuest | IsRoomOwner)]
    filter_backends = [DjangoFilterBackend]
    filterset_class = BookingFilter

    def get_serializer_class(self):
        if self.action == "create":
            return BookingCreateSerializer
        return BookingSerializer
        
        

    def get_queryset(self):
        qs = Booking.objects.select_related("room", "guest", "room__owner")
        user = self.request.user
        
        if not user.is_authenticated:
            return qs.none()    
        
        if user.is_staff or user.is_superuser:
            return qs
        return qs.filter(Q(guest=user) | Q(room__owner=user))


# ----- cancel booking action ------
    @swagger_auto_schema(
        request_body=None,
        responses={200: BookingSerializer} 
    )
    @action(
        detail=True,
        methods=["post"],
        url_path="cancel",
        permission_classes=[IsAuthenticated, IsAdmin | IsBookingGuest | IsRoomOwner],

    )
    def cancel(self, request, pk=None):

        with transaction.atomic():
            try:
                booking = self.get_object()
            except:
                return Response(
                    {"detail": "booking dos not excite!"},
                    status=status.HTTP_404_NOT_FOUND               
                )
            self.check_object_permissions(request=request, obj=booking)

            if booking.status not in (
                Booking.Status.PENDING,
                Booking.Status.CONFIRMED,
            ):
                return Response(
                    {"detail": "This booking can't be canceled"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            booking.status = Booking.Status.CANCELLED
            booking.save(update_fields=["status"])

        return Response(
            BookingSerializer(booking, context={"request": request}).data,
            status=status.HTTP_200_OK,
        )

    
    
    # ----- confirm booking action ------
    @swagger_auto_schema(
        request_body=None,
        responses={200: BookingSerializer})
    
    @action(
        detail=True,
        methods=["post"],
        url_path="confirm",
        permission_classes=[IsAuthenticated, IsAdmin | IsRoomOwner],
    )
    def confirm(self, request, pk=None):
        with transaction.atomic():
            booking = self.get_object()   
            
            self.check_object_permissions(request=request, obj=booking)
            
            if booking.status == Booking.Status.CONFIRMED:
                return Response(
                    {"detail": "This booking already has been confirmed"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            if booking.status != Booking.Status.PENDING:
                return Response(
                    {"detail": "This booking can't be confirmed"},
                    status=status.HTTP_400_BAD_REQUEST
                )




            booking.status = Booking.Status.CONFIRMED
            booking.save(update_fields=["status"])            
            

            
        return Response(
            BookingSerializer(booking, context={"request": request}).data,
            status=status.HTTP_200_OK,
        )
            
