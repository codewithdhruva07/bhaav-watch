
from pydantic import BaseModel, Field, field_validator
from datetime import date
from typing import Literal


class PurchaseRecord(BaseModel):
    item_name: str = Field(min_length=1)
    supplier_name: str = Field(min_length=1)
    quantity: float = Field(gt=0)
    unit: str
    total_amount: float = Field(gt=0)
    purchase_date: date = Field(default_factory=date.today)
    source_type: Literal["manual", "voice", "bill"] = "manual"
    language: str = "en"

    @field_validator("item_name", "supplier_name", "unit")
    @classmethod
    def remove_extra_spaces(cls, value):
        value = value.strip()
        if not value:
            raise ValueError("This field cannot be empty")
        return value

    @property
    def unit_price(self):
        return round(self.total_amount / self.quantity, 2)
