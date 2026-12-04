from fastapi import FastAPI
from app.schemas import PaymentCreate

app = FastAPI(telemetry={"logs": False})

@app.get("/health")

async def check_health():
    return {"status": "ok"}

@app.post("/payments")
async def create_payment(payment: PaymentCreate):
    payment = {'amount_cents' : payment.amount_cents}
    return payment