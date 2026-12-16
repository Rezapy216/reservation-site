from ..api.v1.serializers import RoomCreateSerializer
import pytest

URL = "/api/v1/room/"


def create(client, room_data):
    return client.post(URL, room_data, format="json")


@pytest.mark.django_db
class TestCreateRoom:
    def test_authorized_create_room_returns_201(self, api_client, host, room):
        room_data = RoomCreateSerializer(room).data
        api_client.force_authenticate(user=host)
        response = create(api_client, room_data)

        assert response.status_code == 201

    def test_unauthorized_create_room_returns_401(self, api_client, room):
        room_data = RoomCreateSerializer(room).data
        response = api_client.post(URL, room_data, format="json")
        assert response.status_code == 401
