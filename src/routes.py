import os
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "../templates"))
router = APIRouter()


@router.get("/", response_class=HTMLResponse)
async def home(request: Request):
    response = templates.TemplateResponse(
        "index.html",
        {"request": request, "title": "Home Page"},
    )

    return response


@router.post("/mm1")
async def mm1_solver(request: Request):
    data = await request.json()
    lambdaValue = data["lambdaValue"]
    mu = data["mu"]
    
    if lambdaValue <= 0 or mu <= 0:
        raise HTTPException(status_code=400, detail="λ e μ devem ser maiores que zero.")
    if lambdaValue >= mu:
        raise HTTPException(status_code=400, detail="O sistema é instável (λ deve ser menor que μ).")
    
    ρ = lambdaValue / mu
    P0 = 1 - ρ
    L = ρ / (1 - ρ)
    Lq = (ρ**2) / (1 - ρ)
    W = 1 / (mu - lambdaValue)
    Wq = lambdaValue / (mu * (mu - lambdaValue))
    
    return [
        {"name": "Taxa de chegada (λ)", "value": lambdaValue},
        {"name": "Taxa de serviço (μ)", "value": mu},
        {"name": "Utilização do sistema (ρ)", "value": round(ρ, 4)},
        {"name": "Probabilidade de 0 clientes no sistema (P0)", "value": round(P0, 4)},
        {"name": "Média de clientes no sistema (L)", "value": round(L, 4)},
        {"name": "Média de clientes na fila (Lq)", "value": round(Lq, 4)},
        {"name": "Tempo médio no sistema (W)", "value": round(W, 4)},
        {"name": "Tempo médio na fila (Wq)", "value": round(Wq, 4)},
    ]
