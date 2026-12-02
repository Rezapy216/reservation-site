from rest_framework import serializers
from ...models import Booking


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

        read_only_fields = ["room", "guest", "date_in", "date_out"]

    def to_representation(self, instance):
        data = super().to_representation(instance)
        request = self.context.get("request")

        if not (request and request.user and request.user.is_superuser):
            data.pop("owner_phone_number", None)
            data.pop("guest_phone_number", None)

        return data


class CancelBookingSerializer(serializers.Serializer):
    booking_id = serializers.IntegerField()
