from fastapi import FastAPI
from app.schemas import PaymentCreate
from app.database import insert_payment

app = FastAPI(telemetry={"logs": False})

@app.get("/health")

async def check_health():
    return {"status": "ok"}

@app.post("/payments", status_code=201)
def create_payment(payment: PaymentCreate):
    return insert_payment(payment.amount_cents)