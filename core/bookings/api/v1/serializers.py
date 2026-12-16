from datetime import timedelta
from django.db.models import Q
from django.utils import timezone
from rest_framework import serializers

from ...models import Booking

PENDING_HOLD_MINUTES = 30


class BookingSerializer(serializers.ModelSerializer):
    owner = serializers.IntegerField(source="room.owner.id", read_only=True)
    owner_phone_number = serializers.CharField(
        source="room.owner.phone", read_only=True
    )
    guest_phone_number = serializers.CharField(source="guest.phone", read_only=True)

    class Meta:
        model = Booking
        fields = [
            "id",
            "owner",
            "owner_phone_number",
            "room",
            "guest",
            "guest_phone_number",
            "status",
            "number_of_people",
            "pay_per_night",
            "total_price",
            "date_in",
            "date_out",
        ]
        read_only_fields = [
            "id",
            "room",
            "guest",
            "status",
            "number_of_people",
            "pay_per_night",
            "total_price",
            "date_in",
            "date_out",
        ]

    def to_representation(self, instance):
        data = super().to_representation(instance)
        request = self.context.get("request")

        if not (
            request
            and request.user
            and (request.user.is_superuser or request.user.is_staff)
        ):
            data.pop("owner_phone_number", None)
            data.pop("guest_phone_number", None)

        return data


class BookingCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Booking
        fields = ["room", "number_of_people", "status", "date_in", "date_out"]
        read_only_fields = ["status"]

    def validate(self, data):
        """Validate booking data before creation."""

        if not data.get("room"):
            raise serializers.ValidationError(
                {
                    "room": "Room is required for booking",
                }
            )

        # Check date logic
        date_in = data.get("date_in")
        date_out = data.get("date_out")

        if date_in and date_out and date_in >= date_out:
            raise serializers.ValidationError(
                {"date_out": "date-out date must be after date-in date."}
            )

        # check number of people
        room = data.get("room")
        number_of_people = data.get("number_of_people")

        if room and number_of_people and number_of_people > room.permitted_guests:
            raise serializers.ValidationError(
                {
                    "number_of_people": (
                        f"Room capacity is {room.permitted_guests} "
                        f"cannot book for {number_of_people} people."
                    )
                }
            )

        # Check for overlapping booking
        if room and date_in and date_out:
            limit = timezone.now() - timedelta(minutes=PENDING_HOLD_MINUTES)
            blocking = Q(status=Booking.Status.CONFIRMED) | Q(
                status=Booking.Status.PENDING, created_date__gt=limit
            )
            overlapping = Booking.objects.filter(
                blocking,
                room=room,
                date_out__gt=date_in,
                date_in__lt=date_out,
            )
            if overlapping.filter(status=Booking.Status.CONFIRMED).exists():
                raise serializers.ValidationError(
                    "room already booked in that timeline"
                )
            if overlapping.exists():
                raise serializers.ValidationError("room is pending by another user")

        return data

    def create(self, validated_data):
        request = self.context.get("request")
        room = validated_data["room"]

        validated_data["guest"] = request.user
        validated_data["pay_per_night"] = room.pay_per_night
        validated_data["status"] = Booking.Status.PENDING

        return super().create(validated_data)
