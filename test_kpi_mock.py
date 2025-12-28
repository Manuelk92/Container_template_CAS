from fastapi.testclient import TestClient
from unittest.mock import patch
from main import app
import os


ACCESS_TOKEN = os.getenv("ACCESS_TOKEN")
client: TestClient = TestClient(app)


def test_read_average_loan_amount() -> None:
    # Mocken des DataFrame und der durchschnittlichen Kreditmenge
    with patch("main.df") as mock_df:  # type: DataFrame
        mock_df.__getitem__.return_value.mean.return_value = 4833.33

        # Anforderung an den Endpunkt senden
        response = client.get(
            "/kpi/average_loan_amount",
            headers={"Authorization": f"Bearer {ACCESS_TOKEN}"},
        )

        # Überprüfen, ob die Antwort erfolgreich ist
        assert response.status_code == 200

        # Überprüfen, ob die durchschnittliche Kreditmenge korrekt ist
        assert response.json() == {"average_loan_amount": 4833.33}
