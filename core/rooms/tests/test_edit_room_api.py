# import pytest

# def edit(client, room_id, room_edit_data):
#     URL = f"api/v1/room/{room_id}/"
#     return client.put(URL, room_edit_data, format="json")

# @pytest.mark.django_db
# class TestEditRoom:

#     def test_owner_edit_room_returns_200(api_client, host, room):
#         api_client.force_authenticate(user=host)
#         edited_room = room["pay_per_night"] = "500"

#         response = edit(api_client, )
