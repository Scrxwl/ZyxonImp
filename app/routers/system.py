from fastapi import APIRouter

router = APIRouter(tags=["system"])

@router.get("/status")
def verificar_saude():
    return {"status": "ok"}
