import pytest


def delete(client, room_id):
    url = f"/api/v1/room/{room_id}/"
    return client.delete(url)



@pytest.mark.django_db
class TestDeleteRoom:

    def test_owner_delete_room_returns_204(self, api_client, host, room):

        api_client.force_authenticate(user=host)
        response = delete(api_client, room.id)

        assert response.status_code == 204

    def test_regular_user_delete_room_returns_403(self, api_client, regular_user, room):

        api_client.force_authenticate(user=regular_user)
        response = delete(api_client, room.id)

        assert response.status_code == 403
