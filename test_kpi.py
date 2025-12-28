import os
import pytest
from fastapi.testclient import TestClient
from main import app


ACCESS_TOKEN = os.getenv("ACCESS_TOKEN")
client: TestClient = TestClient(app)


def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Willkommen bei der KPI-API"}


# Test mit fehlerhaften Endpunkt


@pytest.mark.parametrize(
    "endpoint, expected_status",
    [
        ("/kpi/average_loan_amount", 200),
        ("/kpi/average_interest_rate", 200),
        ("/kpi/average_installment", 200),
        ("/kpi/average_annual_income", 200),
        ("/kpi/fully_paid_percentage", 200),
        ("/kpi/average_dti", 200),
    ],
)
def test_endpoints(endpoint: str, expected_status: int):
    response = client.get(endpoint, headers={"Authorization": f"Bearer {ACCESS_TOKEN}"})
    assert response.status_code == expected_status


def test_invalid_endpoint():
    response = client.get("/invalid_endpoint")
    assert response.status_code == 404
