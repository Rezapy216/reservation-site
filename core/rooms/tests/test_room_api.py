from django.urls import reverse

import pytest


@pytest.mark.django_db
class TestRoomApi:

    def test_get_room_response_returns_200(self, api_client, regular_user):
        user = regular_user
        api_client.force_authenticate(user=user)
        url = reverse("rooms:api-v1:room-list")
        response = api_client.get(url)
        assert response.status_code == 200

    def test_get_room_with_anonyms_user_returns_401(self, api_client):
    
        url = reverse("rooms:api-v1:room-list")
        response = api_client.get(url)
        assert response.status_code == 401
    