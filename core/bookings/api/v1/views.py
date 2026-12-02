from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action

from django.db.models import Q
from django_filters.rest_framework import DjangoFilterBackend
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.db import transaction

from datetime import datetime, timedelta

from .serializers import BookingSerializer, CancelBookingSerializer
from .permissions import IsAdminOrReadOnly, IsBookingGuest, IsRoomOwner
from .paginations import DefaultPagination
from .filters import BookingFilter
from ...models import Booking


class BookingModelViewSet(viewsets.ModelViewSet):
    queryset = Booking.objects.select_related("room", "guest", "room__owner")
    serializer_class = BookingSerializer
    pagination_class = DefaultPagination
    permission_classes = [IsAuthenticated, IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend]
    filterset_class = BookingFilter

    def get_queryset(self):
        qs = Booking.objects.select_related("room", "guest", "room__owner")
        user = self.request.user
        if user.is_staff or user.is_superuser:
            return qs
        return qs.filter(Q(guest=user) | Q(room__owner=user))

    @action(
        detail=False,
        methods=["post"],
        url_path="cancel",
        permission_classes=[IsAuthenticated, IsBookingGuest],
        serializer_class=CancelBookingSerializer,
    )
    def cancel(self, request):
        serializer = CancelBookingSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        booking_id = serializer.validated_data["booking_id"]

        with transaction.atomic():
            booking = get_object_or_404(
                self.get_queryset().exclude(status=Booking.Status.CANCELLED),
                pk=booking_id,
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
