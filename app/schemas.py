from pydantic import BaseModel, Field
from uuid import UUID

class PaymentCreate(BaseModel):
    amount_cents: int = Field(gt=0, strict=True)

class PaymentResponse(BaseModel):
    id: UUID
    amount_cents: int = Field(examples=[1590])
    status: str = Field(examples=["pending"])
    provider_id: str | None = Field(examples=["pay_exemplo"])


class GatewayErrorDetail(BaseModel):
    message: str
    id: UUID


class GatewayErrorResponse(BaseModel):
    detail: GatewayErrorDetail


class NotFoundResponse(BaseModel):
    detail: str = Field(examples=["Pagamento não encontrado"])