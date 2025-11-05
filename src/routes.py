import os
import math
from fastapi import APIRouter, HTTPException, Request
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
    lambdaValue = float(data["lambdaValue"])
    mu = float(data["mu"])

    if lambdaValue <= 0 or mu <= 0:
        raise HTTPException(status_code=400, detail="λ e μ devem ser maiores que zero.")
    if lambdaValue >= mu:
        raise HTTPException(
            status_code=400, detail="O sistema é instável (λ deve ser menor que μ)."
        )

    p = lambdaValue / mu
    P0 = 1 - p
    L = lambdaValue / (mu - lambdaValue)
    Lq = (lambdaValue**2) / (mu * (mu - lambdaValue))
    W = 1 / (mu - lambdaValue)
    Wq = lambdaValue / (mu * (mu - lambdaValue))

    return [
        {"name": "Taxa de chegada (λ)", "value": lambdaValue},
        {"name": "Taxa de serviço (μ)", "value": mu},
        {"name": "Taxa de ocupação (ρ)", "value": round(p, 4)},
        {"name": "Probabilidade de 0 clientes no sistema (P0)", "value": round(P0, 4)},
        {"name": "Média de clientes no sistema (L)", "value": round(L, 4)},
        {"name": "Média de clientes na fila (Lq)", "value": round(Lq, 4)},
        {"name": "Tempo médio gasto no sistema por cliente (W)", "value": round(W, 4)},
        {
            "name": "Tempo médio de espera na fila por cliente (Wq)",
            "value": round(Wq, 4),
        },
    ]


@router.post("/mm1k")
async def mm1k_solver(request: Request):
    def P(n):
        return ((1 - p) / (1 - p ** (k + 1))) * (p**n)

    data = await request.json()
    lambda_value = float(data["lambdaValue"])
    mu = float(data["mu"])
    k = int(data["k"])
    client_amount = int(data["clientAmount"])

    print(k)

    if lambda_value <= 0 or mu <= 0:
        raise HTTPException(status_code=400, detail="λ e μ devem ser maiores que zero.")
    if k <= 0:
        raise HTTPException(status_code=400, detail="K deve ser maior que zero.")

    p = lambda_value / mu
    lambda_bar = lambda_value * (1 - P(k))
    L = (p / (1 - p)) - ((k + 1) * (p ** (k + 1))) / (1 - p ** (k + 1))
    Lq = L - (1 - P(0))
    W = L / lambda_bar
    Wq = Lq / lambda_bar

    return [
        {"name": "Taxa de chegada (λ)", "value": lambda_value},
        {"name": "Taxa de serviço (μ)", "value": mu},
        {"name": "Capacidade do sistema (K)", "value": k},
        {"name": "Taxa de ocupação (ρ)", "value": round(p, 4)},
        {
            "name": "Probabilidade de 0 clientes no sistema (P0)",
            "value": round(P(0), 4),
        },
        {
            "name": f"Probabilidade de {client_amount} cliente(s) no sistema (P{client_amount})",
            "value": round(P(client_amount), 4),
        },
        {"name": "Média de clientes no sistema (L)", "value": round(L, 4)},
        {"name": "Média de clientes na fila (Lq)", "value": round(Lq, 4)},
        {"name": "Tempo médio gasto no sistema por cliente (W)", "value": round(W, 4)},
        {
            "name": "Tempo médio de espera na fila por cliente (Wq)",
            "value": round(Wq, 4),
        },
    ]

@router.post("/mm1n")
async def mm1n_solver(request: Request):
    data = await request.json()
    lambda_value = float(data["lambdaValue"])  
    mu = float(data["mu"])                     
    N = int(data["n"])                         

    if lambda_value <= 0 or mu <= 0:
        raise HTTPException(status_code=400, detail="λ e μ devem ser maiores que zero.")
    if N <= 0:
        raise HTTPException(status_code=400, detail="N deve ser maior que zero.")

    ratios = [(N - i) * (lambda_value / mu) for i in range(N)]  
    products = [1]
    for i in range(1, N + 1):
        products.append(products[i - 1] * ratios[i - 1])

    P0 = 1 / sum(products)
    P = [P0 * p for p in products]

    L = sum(n * P[n] for n in range(N + 1))
    Lq = L - (1 - P[0])
    lambda_eff = lambda_value * (N - L)
    W = L / lambda_eff
    Wq = Lq / lambda_eff

    return [
        {"name": "Taxa de chegada (λ)", "value": lambda_value},
        {"name": "Taxa de serviço (μ)", "value": mu},
        {"name": "População total (N)", "value": N},
        {"name": "Probabilidade de 0 clientes (P0)", "value": round(P0, 6)},
        {"name": "Média de clientes no sistema (L)", "value": round(L, 4)},
        {"name": "Média de clientes na fila (Lq)", "value": round(Lq, 4)},
        {"name": "Taxa efetiva de chegada (λe)", "value": round(lambda_eff, 4)},
        {"name": "Tempo médio no sistema (W)", "value": round(W, 4)},
        {"name": "Tempo médio de espera na fila (Wq)", "value": round(Wq, 4)},
    ]