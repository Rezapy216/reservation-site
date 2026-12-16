from django.utils import timezone

from rest_framework.test import APIClient
from datetime import timedelta

import pytest

URL = "/bookings/api/v1/booking/"


def create(client, booking_data, guest):

    if guest:
        client.force_authenticate(user=guest)

    return client.post(URL, booking_data, format="json")


@pytest.mark.django_db
class TestCreateBooking:

    TODAY = timezone.localdate()

    def test_create_booking_returns_201(self, api_client, guest, room):

        booking_data = {
            "room": room.id,
            "number_of_people": 2,
            "date_in": str(self.TODAY + timedelta(days=5)),
            "date_out": str(self.TODAY + timedelta(days=10)),
        }

        response = create(api_client, booking_data, guest=guest)

        assert response.status_code == 201
        assert response.data["room"] == room.id
        assert response.data["status"] == "pending"

    def test_create_overlapped_booking(self, api_client, guest, room):
        booking_1_data = {
            "room": room.id,
            "number_of_people": 2,
            "date_in": str(self.TODAY + timedelta(days=5)),
            "date_out": str(self.TODAY + timedelta(days=10)),
        }

        booking_1 = create(api_client, booking_1_data, guest=guest)
        assert booking_1.status_code == 201

        booking_2_data = {
            "room": room.id,
            "number_of_people": 2,
            "date_in": str(self.TODAY + timedelta(days=7)),
            "date_out": str(self.TODAY + timedelta(days=12)),
        }

        booking_2 = create(api_client, booking_2_data, guest=guest)
        assert booking_2.status_code == 400

    def test_unauthorized_user_create_booking_returns_401(self, api_client, room):

        booking_data = {
            "room": room.id,
            "number_of_people": 2,
            "date_in": str(self.TODAY + timedelta(days=5)),
            "date_out": str(self.TODAY + timedelta(days=10)),
        }

        response = api_client.post(URL, booking_data, format="json")

        assert response.status_code == 401

    def test_date_out_less_than_date_in_return_400(self, api_client, guest, room):

        booking_data = {
            "room": room.id,
            "number_of_people": 2,
            "date_in": str(self.TODAY + timedelta(days=10)),
            "date_out": str(self.TODAY + timedelta(days=5)),
        }

        response = create(api_client, booking_data, guest=guest)

        assert response.status_code == 400

    def test_booking_over_capacity_returns_400(self, api_client, guest, room):

        booking_data = {
            "room": room.id,
            "number_of_people": 99,
            "date_in": str(self.TODAY + timedelta(days=5)),
            "date_out": str(self.TODAY + timedelta(days=10)),
        }

        response = create(api_client, booking_data, guest=guest)

        assert response.status_code == 400

    def test_missing_required_fields_returns_400(self, api_client, guest, room):

        booking_data = {
            "room": room.id,
            # missing number_of_people field
            "date_in": str(self.TODAY + timedelta(days=5)),
            "date_out": str(self.TODAY + timedelta(days=10)),
        }

        response = create(api_client, booking_data, guest=guest)

        assert response.status_code == 400
