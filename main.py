from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from prometheus_fastapi_instrumentator import Instrumentator
from prometheus_client import Counter, Histogram
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from fastapi import Request
import pandas as pd
import logging.config
from typing import Dict, Any
import json
import os


ACCESS_TOKEN = os.getenv("ACCESS_TOKEN")

app = FastAPI()
templates = Jinja2Templates(directory="templates")


# Instrument FastAPI app with Prometheus metrics
Instrumentator().instrument(app).expose(app)

# Metriken Definieren
REQUEST_COUNT = Counter("request_count", "Anzahl der HTTP-Anfragen")
REQUEST_LATENCY = Histogram("request_latency_seconds", "Latenz der HTTP_Anfragen")


# Logger-Konfiguration
logging_config = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {"standard": {"format": "%(asctime)s - %(levelname)s - %(message)s"}},
    "handlers": {
        "file_handler": {
            "class": "logging.FileHandler",
            "filename": "app.log",
            "formatter": "standard",
        }
    },
    "loggers": {
        "": {"handlers": ["file_handler"], "level": "DEBUG", "propagate": True}
    },
}

logging.config.dictConfig(logging_config)


# HTTPBearer für Token-Authentifizierung
bearer = HTTPBearer()

# Funktion zur Überprüfung des Zugriffstokens


async def get_current_token(token: HTTPAuthorizationCredentials = Depends(bearer)):
    if token.credentials != f"{ACCESS_TOKEN}":
        raise HTTPException(status_code=401, detail="Invalid access token")
    return {"token": token}


# Routen

# Lade Daten
df: pd.DataFrame = pd.read_csv("data/small_sample.csv")


@app.get("/")
def read_root() -> Dict[str, str]:
    """
    Endpunkt für die Startseite, der eine Willkommensnachricht zurückgibt.
    """
    REQUEST_COUNT.inc()
    with REQUEST_LATENCY.time():
        return {"message": "Willkommen bei der KPI-API"}


@app.get("/data")
def get_all_data(current_token: str = Depends(get_current_token)) -> Dict[str, Any]:
    """
    Gibt alle Daten im DataFrame zurück.
    """
    logging.info("Alle Daten abgerufen.")
    REQUEST_COUNT.inc()
    with REQUEST_LATENCY.time():
        return json.loads(df.to_json())


# Route für die Indexseite


@app.get("/web_data")
def get_all_data_for_web() -> Dict[str, Any]:
    """
    Gibt alle Daten im DataFrame zurück.
    """
    logging.info("Alle Daten abgerufen.")
    return json.loads(df.to_json())


@app.get("/webui", response_class=HTMLResponse)
async def read_item(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


# KPIs berechnen
average_loan_amount: float = df["loan_amnt"].mean()
average_interest_rate: float = df["int_rate"].mean()
average_installment: float = df["installment"].mean()
average_annual_income: float = df["annual_inc"].mean()
fully_paid_percentage: float = (df["loan_status"] == "Fully Paid").mean() * 100
average_dti: float = df["dti"].mean()

# Routen für KPIs


@app.get("/kpi/average_loan_amount")
def read_average_loan_amount(
    current_token: str = Depends(get_current_token),
) -> Dict[str, float]:
    """
    Gibt den durchschnittlichen Kreditbetrag zurück, gerundet auf zwei Dezimalstellen.
    """
    logging.info("Durchschnittlicher Kreditbetrag abgerufen.")
    REQUEST_COUNT.inc()
    with REQUEST_LATENCY.time():
        return {"average_loan_amount": round(average_loan_amount, 2)}


@app.get("/kpi/average_interest_rate")
def read_average_interest_rate(
    current_token: str = Depends(get_current_token),
) -> Dict[str, float]:
    """
    Gibt die durchschnittliche Zinssatz zurück, gerundet auf zwei Dezimalstellen.
    """
    logging.info("Durchschnittlicher Zinssatz abgerufen.")
    REQUEST_COUNT.inc()
    with REQUEST_LATENCY.time():
        return {"average_interest_rate": round(average_interest_rate, 2)}


@app.get("/kpi/average_installment")
def read_average_installment(
    current_token: str = Depends(get_current_token),
) -> Dict[str, float]:
    """
    Gibt die durchschnittliche Rate zurück, gerundet auf zwei Dezimalstellen.
    """
    logging.info("Durchschnittliche Rate abgerufen.")
    REQUEST_COUNT.inc()
    with REQUEST_LATENCY.time():
        return {"average_installment": round(average_installment, 2)}


@app.get("/kpi/average_annual_income")
def read_average_annual_income(
    current_token: str = Depends(get_current_token),
) -> Dict[str, float]:
    """
    Gibt das durchschnittliche jährliche Einkommen zurück, gerundet auf zwei Dezimalstellen.
    """
    logging.info("Durchschnittliches jährliches Einkommen abgerufen.")
    REQUEST_COUNT.inc()
    with REQUEST_LATENCY.time():
        return {"average_annual_income": round(average_annual_income, 2)}


@app.get("/kpi/fully_paid_percentage")
def read_fully_paid_percentage(
    current_token: str = Depends(get_current_token),
) -> Dict[str, float]:
    """
    Gibt den Prozentsatz der vollständig zurückgezahlten Kredite zurück, gerundet auf zwei Dezimalstellen.
    """
    logging.info("Prozentsatz der vollständig zurückgezahlten Kredite abgerufen.")
    REQUEST_COUNT.inc()
    with REQUEST_LATENCY.time():
        return {"fully_paid_percentage": round(fully_paid_percentage, 2)}


@app.get("/kpi/average_dti")
def read_average_dti(
    current_token: str = Depends(get_current_token),
) -> Dict[str, float]:
    """
    Gibt das durchschnittliche Verhältnis von Schulden zu Einkommen zurück, gerundet auf zwei Dezimalstellen.
    """
    logging.info("Durchschnittliches Verhältnis von Schulden zu Einkommen abgerufen.")
    REQUEST_COUNT.inc()
    with REQUEST_LATENCY.time():
        return {"average_dti": round(average_dti, 2)}
