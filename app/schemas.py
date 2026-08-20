from pydantic import BaseModel, Field
from decimal import Decimal

#modelo produto nome:tipo = Field(validações) -> ge= maior ou igual/gt = maior que/ le e lt é com menor
class ProductCreate(BaseModel): 
    name:str = Field(min_length=2, max_length=120)
    quantity:int = Field(default=0, ge=0)
    unit_cost_brl:Decimal = Field(ge=0, decimal_places=2)
    margin_percent:Decimal = Field(default=30, ge=0, lt=100)