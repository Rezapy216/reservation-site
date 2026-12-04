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

        if not (request and request.user and (request.user.is_superuser or request.user.is_staff)):
            data.pop("owner_phone_number", None)
            data.pop("guest_phone_number", None)

        return data


class BookingCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Booking
        fields = ["room", "number_of_people", "date_in", "date_out"]

    def create(self, validated_data):
        request = self.context.get("request")
        validated_data["guest"] = request.user
        # room = validated_data["room"]
        # validated_data["pay_per_night"] = room.price
        # validated_data["status"] = Booking.Status.PENDING
        return super().create(validated_data)
