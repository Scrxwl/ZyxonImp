from pydantic import BaseModel, Field
from decimal import Decimal
from datetime import datetime
from typing import Literal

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

class ImportCalculationRequest(BaseModel):
    product_currency: Literal["USD", "EUR", "CNY"]
    product_amount: Decimal = Field(gt=0, decimal_places=2)
    freight_currency: Literal["USD", "EUR", "CNY", "BRL"] = "BRL" #Usa o BRL se a moeda não for especificada
    freight_amount: Decimal = Field(ge=0, decimal_places=2, default=0)
    taxes_brl: Decimal = Field(ge=0, decimal_places=2, default=0)
    other_costs_brl: Decimal = Field(ge=0, decimal_places=2, default=0)
    quantity: int = Field(gt=0)
    margin_percent: Decimal = Field(ge=0, lt=100, decimal_places=2)

class ImportCalculationResponse(BaseModel):
    product_currency: str
    product_amount: Decimal
    product_exchange_rate: Decimal
    product_cost_brl: Decimal
    freight_currency: str
    freight_amount: Decimal
    freight_exchange_rate: Decimal | None
    freight_cost_brl: Decimal
    taxes_brl: Decimal
    other_costs_brl: Decimal
    total_import_cost_brl: Decimal
    quantity: int
    unit_cost_brl: Decimal
    margin_percent: Decimal
    suggested_sale_price_brl: Decimal
    expected_profit_per_unit_brl: Decimal
    projected_profit_brl: Decimal

class SaleCreate(BaseModel):
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0)
    unit_sale_price_brl: Decimal = Field(gt=0, decimal_places=2)

class SaleResponse(BaseModel):
    id: int
    product_id: int
    product_name: str
    quantity: int
    unit_cost_brl: Decimal
    unit_sale_price_brl: Decimal
    total_revenue_brl: Decimal
    profit_brl: Decimal
    status: Literal["completed", "cancelled"]
    sold_at: datetime
    cancelled_at: datetime | None
    cancellation_reason: str | None

class SaleCancelRequest(BaseModel):
    cancellation_reason: str = Field(min_length=3, max_length=255)
