import sqlite3

from fastapi import APIRouter, HTTPException

from app.crud import (
    create_product,
    delete_product,
    get_product,
    list_products,
    update_product,
)
from app.schemas import ProductCreate, ProductResponse, ProductUpdate


router = APIRouter(prefix="/products", tags=["products"])


@router.post("", status_code=201)
def add_product(product: ProductCreate):
    product_id = create_product(product)
    return {
        "id": product_id,
        "message": "Produto adicionado",
    }


@router.get("", response_model=list[ProductResponse])
def get_products():
    return list_products()


@router.get("/{product_id}", response_model=ProductResponse)
def read_product(product_id: int):
    product = get_product(product_id)

    if product is None:
        raise HTTPException(
            status_code=404,
            detail="Produto não encontrado",
        )

    return product


@router.delete("/{product_id}")
def remove_product(product_id: int):
    try:
        deleted = delete_product(product_id)
    except sqlite3.IntegrityError as error:
        raise HTTPException(
            status_code=409,
            detail="Produto com vendas não pode ser excluído",
        ) from error

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Produto não encontrado",
        )

    return {
        "id": product_id,
        "message": "Produto removido",
    }


@router.put("/{product_id}", response_model=ProductResponse)
def edit_product(product_id: int, product: ProductUpdate):
    updated = update_product(product_id, product)

    if not updated:
        raise HTTPException(
            status_code=404,
            detail="Produto não encontrado",
        )

    return get_product(product_id)
