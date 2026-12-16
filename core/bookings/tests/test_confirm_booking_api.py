from bookings.models import Booking

import pytest


def confirm(client, booking_id):
    URL = f"/bookings/api/v1/booking/{booking_id}/confirm/"
    return client.post(URL, format="json")


@pytest.mark.django_db
class TestConfirmBooking:

    def test_host_can_confirm_booking(self, api_client, host, booking):
        api_client.force_authenticate(user=host)
        response = confirm(api_client, booking.id)

        assert response.status_code == 200
        booking.refresh_from_db()
        assert booking.status == Booking.Status.CONFIRMED

    def test_guest_cant_confirm_booking(self, api_client, guest, booking):
        api_client.force_authenticate(user=guest)
        response = confirm(api_client, booking.id)

        assert response.status_code == 403
        booking.refresh_from_db()
        assert booking.status == Booking.Status.PENDING

    @pytest.mark.parametrize(
        "status",
        [Booking.Status.CANCELLED, Booking.Status.EXPIRED],
    )
    def test_cant_confirm_not_pending_booking(self, api_client, host, booking, status):

        api_client.force_authenticate(user=host)

        booking.status = status
        booking.save()
        response = confirm(api_client, booking.id)

        assert response.status_code == 400
        booking.refresh_from_db()
        assert booking.status == status

    def test_try_confirm_confirmed_booking(self, api_client, host, booking):

        api_client.force_authenticate(user=host)
        booking.status = Booking.Status.CONFIRMED
        booking.save()

        response = confirm(api_client, booking.id)
        assert response.status_code == 400
        booking.refresh_from_db()
        assert booking.status == Booking.Status.CONFIRMED

    def test_regular_user_cannot_confirm(self, api_client, regular_user, booking):
        api_client.force_authenticate(user=regular_user)
        response = confirm(api_client, booking.id)

        assert response.status_code == 404
        booking.refresh_from_db()
        assert booking.status == Booking.Status.PENDING

    def test_nonexistent_booking_returns_404(self, api_client, guest):
        api_client.force_authenticate(user=guest)
        assert (
            confirm(api_client, 99999).status_code == 404
        )  # booking 99999 probable wont exist

    def test_anonymous_is_rejected(self, api_client, booking):
        assert confirm(api_client, booking.id).status_code in (401, 403)

    @pytest.mark.parametrize(
        "booking_id", [{}, {"booking_id": "abc"}, {"booking_id": None}]
    )
    def test_invalid_payload_returns_400(self, api_client, guest, booking_id):

        URL = f"/bookings/api/v1/booking/{booking_id}/confirm/"
        api_client.force_authenticate(user=guest)

        response = api_client.post(URL, format="json")

        assert response.status_code in (404, 400)
