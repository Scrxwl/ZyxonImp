from fastapi import FastAPI

app = FastAPI(
    title="ImportaHub",
    description="Hub para gestão de importações, estoque e vendas",
    version="0.1.0",
)


@app.get("/")
def pagina_inicial():
    return {
        "aplicacao": "zyxonHub",
        "status": "funcionando",
    }


@app.get("/status")
def verificar_saude():
    return {"status": "ok"}