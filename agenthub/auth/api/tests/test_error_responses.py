import pytest
from rest_framework.test import APIClient

@pytest.mark.django_db
def test_unauthenticated_error_uses_shared_shape():
    client = APIClient()

    response = client.post(
        "/api/v1/auth/user/switch-company/",
        {"company_id": 1},
        format="json",
    )

    assert response.status_code == 401
    assert response.data["success"] is False
    assert "message" in response.data
    assert "errors" in response.data