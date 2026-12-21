import pytest

URL = "/accounts/api/v1/jwt/create/"


def login(client, user):
    return client.post(URL, user, format="json")


@pytest.mark.django_db
class TestLoginApi:

    def test_login_with_valid_data_returns_200(self, api_client, regular_user):

        response = login(
            api_client, {"email": regular_user.email, "password": "test@1234"} # nosec B105
        )
        assert response.status_code == 200

        # if access token is in response
        assert "access" in response.data or "access_token" in response.data

        # if refresh token is in response
        assert "refresh" in response.data or "refresh_token" in response.data

        # tokens must not be empty
        assert response.data["access"] or response.data["access_token"]
        assert response.data["refresh"] or response.data["refresh_token"]

    def test_login_with_wrong_password_returns_401(self, api_client, regular_user):
        response = login(api_client, {"email": regular_user.email, "password": "wrong"}) # nosec B105

        assert response.status_code == 401

    def test_login_with_nonexistent_user_returns_401(self, api_client):
        response = login(
            api_client, {"email": "nonexistent@example.com", "password": "anypassword"} # nosec B105
        )

        assert response.status_code == 401
