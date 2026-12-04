from uuid import UUID
from fastapi import FastAPI, HTTPException
from app.schemas import (
    GatewayErrorResponse,
    NotFoundResponse,
    PaymentResponse,
    PaymentCreate,
)
from app.database import get_payment, insert_payment
from contextlib import asynccontextmanager
from app import database

import httpx

from app.database import get_payment, insert_payment, record_gateway_result
from app.gateway import create_pix_charge

@asynccontextmanager
async def lifespan(app: FastAPI):
    database.init_db()
    yield

app = FastAPI(telemetry={"logs": False}, lifespan=lifespan)

@app.get("/health")

async def check_health():
    return {"status": "ok"}

@app.post(
    "/payments", 
    status_code=201,
    summary="Criar uma cobrança Pix",
    response_model=PaymentResponse,
    responses={
        502: {"model": GatewayErrorResponse, "description": "Falha no gateway"},
        504: {"model": GatewayErrorResponse, "description": "Tempo de resposta excedido"},
    },
)

def create_payment(payment: PaymentCreate):
    local_payment = insert_payment(payment.amount_cents)
    payment_id = local_payment["id"]

    try:
        charge = create_pix_charge(payment.amount_cents, payment_id)
    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail={"message": "Tempo de resposta do gateway excedido", "id": payment_id},
        )
    except httpx.HTTPStatusError as erro:
        if erro.response.status_code == 400:
            record_gateway_result(payment_id, None, "failed")
            raise HTTPException(
                status_code=502,
                detail={"message": "O gateway recusou a cobrança", "id": payment_id},
            ) from erro 

        raise HTTPException(
            status_code=502,
            detail={"message": "Erro na resposta do gateway", "id": payment_id},
        ) from erro 
    
    except httpx.HTTPError:
        raise HTTPException(
            status_code=502,
            detail={"message": "Falha na integração com o gateway", "id": payment_id},
        )

    record_gateway_result(payment_id, charge["id"], charge["status"])
    return get_payment(payment_id)

@app.get(
    "/payments/{payment_id}",
    summary="Consultar um pagamento pelo ID local",
    response_model=PaymentResponse,
    responses={
        404: {"model": NotFoundResponse, "description": "Pagamento não encontrado"},
    },
)

def read_payment(payment_id: UUID):
    payment = get_payment(str(payment_id))
    if payment is None:
        raise HTTPException(status_code=404, detail="Pagamento não encontrado")
    return payment