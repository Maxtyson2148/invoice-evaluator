from decimal import Decimal
from pydantic import BaseModel, Field
from typing import Optional

class LineItem(BaseModel):
    description: str = ""
    quantity: Decimal = Field(default=Decimal("0"), ge=0)
    unit_price: Decimal = Field(default=Decimal("0"), ge=0)
    amount: Optional[Decimal] = None

class Invoice(BaseModel):
    vendor: str = ""
    invoice_number: str = ""
    invoice_date: str = ""
    due_date: str = ""
    currency: str = "INR"
    line_items: list[LineItem] = Field(default_factory=list)
    subtotal: Optional[Decimal] = None
    tax: Optional[Decimal] = None
    total: Optional[Decimal] = None
