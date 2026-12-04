from uuid import UUID
from fastapi import FastAPI, HTTPException
from app.schemas import PaymentCreate
from app.database import get_payment, insert_payment

app = FastAPI(telemetry={"logs": False})

@app.get("/health")

async def check_health():
    return {"status": "ok"}

@app.post("/payments", status_code=201)
def create_payment(payment: PaymentCreate):
    return insert_payment(payment.amount_cents)

@app.get("/payments/{payment_id}")
def read_payment(payment_id: UUID):
    payment = get_payment(str(payment_id))
    if payment is None:
        raise HTTPException(status_code=404, detail="Pagamento não encontrado")
    return payment