from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn

app = FastAPI(title="Modelo M/M/1 - Fila de Espera")

class MM1Input(BaseModel):
    lambda_: float  # taxa de chegada (λ)
    mu: float       # taxa de serviço (μ)

@app.post("/mm1")
def calcular_mm1(dados: MM1Input):
    λ = dados.lambda_
    μ = dados.mu

    if λ <= 0 or μ <= 0:
        raise HTTPException(status_code=400, detail="λ e μ devem ser maiores que zero.")
    if λ >= μ:
        raise HTTPException(status_code=400, detail="O sistema é instável (λ deve ser menor que μ).")

    ρ = λ / μ
    P0 = 1 - ρ
    L = ρ / (1 - ρ)
    Lq = (ρ ** 2) / (1 - ρ)
    W = 1 / (μ - λ)
    Wq = λ / (μ * (μ - λ))

    return {
        "λ (taxa de chegada)": λ,
        "μ (taxa de serviço)": μ,
        "ρ (utilização do sistema)": round(ρ, 4),
        "P₀ (probabilidade de 0 clientes)": round(P0, 4),
        "L (número médio no sistema)": round(L, 4),
        "Lq (número médio na fila)": round(Lq, 4),
        "W (tempo médio no sistema)": round(W, 4),
        "Wq (tempo médio na fila)": round(Wq, 4)
    }


if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
