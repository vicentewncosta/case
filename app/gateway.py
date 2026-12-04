import os 
from datetime import date, timedelta
from pathlib import Path

import httpx
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

PAYMENTS_URL ="https://api-sandbox.asaas.com/v3/payments"

def create_pix_charge(amount_cents: int, reference: str) -> dict:
    response = httpx.post(
        PAYMENTS_URL,
        headers={
            "access_token": os.environ["ASAAS_API_KEY"],
            "User-Agent": "case-dev",
        },
        json={
            "customer": os.environ["ASAAS_CUSTOMER_ID"],
            "billingType": "PIX",
            "value": amount_cents / 100,
            "dueDate": (date.today() + timedelta(days=1)).isoformat(),
            "externalReference": reference,
        },
        timeout=15,
    )
    response.raise_for_status()
    return response.json()