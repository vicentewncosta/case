from pydantic import BaseModel, Field

class PaymentCreate(BaseModel):
    amount_cents: int = Field(gt=0, strict=True)
