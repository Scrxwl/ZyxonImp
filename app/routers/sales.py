from fastapi import APIRouter, HTTPException, status
from app.crud import cancel_sale, create_sale, list_sales
from app.exceptions import (
    InsufficientStockError,
    ProductNotFoundError,
    SaleAlreadyCancelledError,
    SaleNotFoundError,
)
from app.schemas import SaleCancelRequest, SaleCreate, SaleResponse

router = APIRouter(prefix="/sales", tags=["sales"])

@router.post("", response_model=SaleResponse, status_code=status.HTTP_201_CREATED,)
def add_sale(sale: SaleCreate) -> SaleResponse:
    try:
        return create_sale(sale)
    except ProductNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except InsufficientStockError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error

@router.get("", response_model=list[SaleResponse])
def get_sales() -> list[SaleResponse]:
    return list_sales()

@router.post("/{sale_id}/cancel", response_model=SaleResponse)
def cancel_registered_sale(sale_id: int, cancellation: SaleCancelRequest,) -> SaleResponse:
    try:
        return cancel_sale(sale_id, cancellation)
    except SaleNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except SaleAlreadyCancelledError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
