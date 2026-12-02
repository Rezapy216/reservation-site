
from bookings.models import Booking

import pytest


URL = "/bookings/api/v1/booking/cancel/"


def cancel(client, booking_id):
    return client.post(URL, {"booking_id": booking_id}, format="json")

@pytest.mark.django_db
class TestCancelBooking:
    def test_guest_can_cancel_pending_booking(self, api_client, guest, booking):
        api_client.force_authenticate(user=guest)
        response = cancel(api_client, booking.id)
        
        assert response.status_code == 200
        booking.refresh_from_db()
        assert booking.status == Booking.Status.CANCELLED
        
    
    def test_guest_can_cancel_confirmed_booking(self, api_client, guest, booking):
        
        booking.status = Booking.Status.CONFIRMED
        booking.save()
        
        api_client.force_authenticate(user=guest)
        response = cancel(api_client, booking.id)
        
        assert response.status_code == 200


    def test_already_cancelled_booking_returns_404(self, api_client, guest, booking):
        
        booking.status = Booking.Status.CANCELLED
        booking.save()
        
        api_client.force_authenticate(user=guest)
        response = cancel(api_client, booking.id)
        
        assert response.status_code == 404
    
    def test_expired_booking_returns_400(self, api_client, guest, booking):
        booking.status = Booking.Status.EXPIRED
        booking.save()
        
        api_client.force_authenticate(user=guest)
        response = cancel(api_client, booking.id)
        
        assert response.status_code == 400
        
    def test_other_user_cannot_cancel(self, api_client, other_user, booking):
        api_client.force_authenticate(user=other_user)
        response = cancel(api_client, booking.id)
        
        assert response.status_code == 404
        booking.refresh_from_db
        assert booking.status == Booking.Status.PENDING 
            
    def test_nonexistent_booking_returns_404(self, api_client, guest):
        api_client.force_authenticate(user=guest)
        assert cancel(api_client, 99999).status_code == 404 # booking 99999 probable wont exist
        
        
    def test_anonymous_is_rejected(self, api_client, booking):
        assert cancel(api_client, booking.id).status_code in (401, 403)
        
    
    @pytest.mark.parametrize("payload", [{}, {"booking_id": "abc"}, {"booking_id": None}])
    def test_invalid_payload_returns_400(self, api_client, guest, payload):
        api_client.force_authenticate(user=guest)
        
        response = api_client.post(URL, payload, format="json")
        
        assert response.status_code == 400