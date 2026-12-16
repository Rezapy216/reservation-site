from accounts.api.v1.serializers.accounts_serializers import RegistrationSerializer
from django.contrib.auth import get_user_model

import pytest


User = get_user_model()

URL = "/accounts/api/v1/registration/"

def register(client, user_payload):
    return client.post(URL, user_payload, format="json")

@pytest.mark.django_db
class TestRegistrationApi:
    
    def test_register_with_valid_data_returns_201(self, api_client, user_payload):
        response = register(api_client, user_payload)
        assert response.status_code == 201
        
        user = User.objects.filter(email=user_payload["email"]).first()
        assert user is not None
        
        # being sure about the password has been hashed
        assert user.password != user_payload["password"] 
        assert user.check_password(user_payload["password"])
        
    def test_register_with_invalid_data_returns_400(self, api_client, user_payload):
        user_payload["email"] = "not_an_email"
        response = register(api_client, user_payload)
        
        assert response.status_code == 400
        

    def test_register_does_not_return_password_in_response(self, api_client, user_payload):
        response = register(api_client, user_payload)
        assert "password" not in response.data
        assert "confirm_password" not in response.data
        
    def test_register_with_mismatched_password_returns_400(self, api_client, user_payload):
        user_payload["confirm_password"] = "mismatch@password1234"
        response = register(api_client, user_payload)
        
        assert response.status_code == 400 
        
    def test_register_duplicate_email_returns_400(self, api_client, user_payload):
        register(api_client, user_payload)
        
        response = register(api_client, user_payload)
        assert response.status_code == 400
        
    def test_register_missing_required_fields_returns_400(self, api_client):
        response = register(api_client, {})
        assert response.status_code == 400
        
    def test_register_with_weak_password_returns_400(self, api_client, user_payload):
        user_payload["password"] = "123"
        user_payload["confirm_password"] = "123"
        response = register(api_client, user_payload)
        assert response.status_code == 400    