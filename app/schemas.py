from pydantic import BaseModel, Field
from decimal import Decimal
from datetime import datetime

#modelo produto nome:tipo = Field(validações) -> ge= maior ou igual/gt = maior que/ le e lt é com menor
class ProductCreate(BaseModel): 
    name:str = Field(min_length=2, max_length=120)
    quantity:int = Field(default=0, ge=0)
    unit_cost_brl:Decimal = Field(ge=0, decimal_places=2)
    margin_percent:Decimal = Field(default=30, ge=0, lt=100)

class ProductResponse(BaseModel):
    id: int
    name: str
    quantity: int
    unit_cost_brl: Decimal
    margin_percent: Decimal
    created_at: datetime
    updated_at: datetime

class ProductUpdate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    quantity: int = Field(ge=0)
    unit_cost_brl: Decimal = Field(ge=0, decimal_places=2)
    margin_percent: Decimal = Field(ge=0, lt=100)

class CurrencyConversionResponse(BaseModel):
    source_currency: str
    target_currency: str
    original_amount: Decimal
    exchange_rate: Decimal
    converted_amount_brl: Decimal

class PriceSuggestionRequest(BaseModel):
    cost_brl: Decimal = Field(ge=0, decimal_places=2)
    margin_percent: Decimal = Field(ge=0, lt=100, decimal_places=2)

class PriceSuggestionResponse(BaseModel):
    cost_brl: Decimal
    margin_percent: Decimal
    suggested_sale_price_brl: Decimal
    expected_profit_brl: Decimal



