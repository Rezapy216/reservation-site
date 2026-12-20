from datetime import timedelta


from django.contrib.auth import get_user_model
from django.utils import timezone

from bookings.models import Booking
from rooms.models import Room, Amenity

import pytest

User = get_user_model()


@pytest.fixture
def api_client():
    from rest_framework.test import APIClient

    return APIClient()


def make_user(phone, email):
    # we use our costume create method that called create_user
    return User.objects.create_user(
        phone=phone,
        email=email,
        password="test@1234",
        # confirm_password="test@1234",
        name="test-case",
    )


@pytest.fixture
def host(db):
    return make_user("09120000001", "host@test.com")


@pytest.fixture
def guest(db):
    return make_user("09120000002", "guest@test.com")


@pytest.fixture
def regular_user(db):
    # is not necessary to be unauthenticated or unauthorized
    return make_user("09120000003", "regular@test.com")


@pytest.fixture
def user_payload(db):
    return {
        "phone": "09120000004",
        "email": "user@test.com",
        "name": "test-case-user",
        "password": "test@1234",
        "confirm_password": "test@1234",
    }


@pytest.fixture
def amenity(db):
    return Amenity.objects.create(name="test-amenity")


@pytest.fixture
def room(host, amenity):
    room = Room.objects.create(
        owner=host,
        name="room-test-case",
        pay_per_night=299,
        permitted_guests=3,
    )

    room.amenities.set([amenity])

    return room


@pytest.fixture
def booking(room, guest):
    # note: model will refuse past day booking
    today = timezone.localdate()
    return Booking.objects.create(
        room=room,
        guest=guest,
        date_in=today + timedelta(days=5),
        date_out=today + timedelta(days=80),
        number_of_people=2,
    )
