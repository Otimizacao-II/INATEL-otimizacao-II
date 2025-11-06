from .mms import mms_metrics
import os
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import math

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
    n = int(data["clientAmount"])
    t = float(data["time"])

    if lambdaValue <= 0 or mu <= 0:
        raise HTTPException(status_code=400, detail="λ e μ devem ser maiores que zero.")
    if lambdaValue >= mu:
        raise HTTPException(
            status_code=400, detail="O sistema é instável (λ deve ser menor que μ)."
        )

    # Probabilidade de que sistema esteja ocupado (taxa de ocupação do sistema (p))
    p = lambdaValue / mu

    # Probabilidade de que sistema esteja ocioso
    P0 = 1 - p

    # Probabilidade de haver n clientes no sistema
    def P(n):
        p = lambdaValue / mu
        return P0 * (p**n)

    # Probabilidade de que o número de clientes no sistema seja superior a um certo valor r
    def P_N_gt_r(r):
        return p ** (r + 1)

    # Probabilidade do tempo de espera no sistema (W) > t:
    def P_W_gt_t(t):
        if t < 0:
            raise HTTPException(
                status_code=400,
                detail="O sistema é instável (t deve ser maior ou igual a 0).",
            )
        return math.exp((-mu) * (1 - p) * t)

    # Probabilidade do tempo de espera na fila (Wq) > t
    def P_Wq_gt_t(t):
        if t < 0:
            raise HTTPException(
                status_code=400,
                detail="O sistema é instável (t deve ser maior ou igual a 0).",
            )
        return p * math.exp((-mu) * (1 - p) * t)

    # Número médio de clientes no sistema (L)
    L = lambdaValue / (mu - lambdaValue)

    # Número médio de clientes na fila (Lq)
    Lq = (lambdaValue**2) / (mu * (mu - lambdaValue))

    # Tempo médio gasto no sistema por cliente (W)
    W = 1 / (mu - lambdaValue)

    # Tempo médio de espera na fila por cliente (Wq)
    Wq = lambdaValue / (mu * (mu - lambdaValue))

    # Probabilidade de ocorrer n chegadas em um intervalo de tempo t
    def P_A_n_in_t(n, t):
        if n < 0:
            raise HTTPException(
                status_code=400,
                detail="O número de chegadas deve ser maior ou igual a 0.",
            )
        if t < 0:
            raise HTTPException(
                status_code=400,
                detail="O tempo deve ser maior ou igual a 0.",
            )
        return math.exp(-lambdaValue * t) * ((lambdaValue * t) ** n) / math.factorial(n)

    def P_D_n_in_t(n, t):
        if n < 0:
            raise HTTPException(
                status_code=400,
                detail="O número de atendimentos deve ser maior ou igual a 0.",
            )
        if t < 0:
            raise HTTPException(
                status_code=400,
                detail="O tempo deve ser maior ou igual a 0.",
            )
        return math.exp(-mu * t) * ((mu * t) ** n) / math.factorial(n)

    return [
        {"name": "Taxa de chegada (λ)", "value": lambdaValue},
        {"name": "Taxa de serviço (μ)", "value": mu},
        {
            "name": "Probabilidade de 0 clientes no sistema (P0)",
            "value": round(P(0), 4),
        },
        {
            "name": f"Probabilidade de {n} cliente(s) no sistema (P{n})",
            "value": round(P(n), 4),
        },
        {
            "name": f"Probabilidade de que o número de clientes no sistema seja superior a {n}",
            "value": round(P_N_gt_r(n), 4),
        },
        {
            "name": "Probabilidade de que sistema esteja ocioso",
            "value": round(P0, 4),
        },
        {
            "name": "Probabilidade de que sistema esteja ocupado (ρ)",
            "value": round(p, 4),
        },
        {
            "name": f"Probabilidade do tempo de espera no sistema (W > {t})",
            "value": round(P_W_gt_t(t), 4),
        },
        {
            "name": f"Probabilidade do tempo de espera na fila (Wq > {t})",
            "value": round(P_Wq_gt_t(t), 4),
        },
        {"name": "Número médio de clientes no sistema (L)", "value": round(L, 4)},
        {"name": "Número médio de clientes na fila (Lq)", "value": round(Lq, 4)},
        {"name": "Tempo médio gasto no sistema por cliente (W)", "value": round(W, 4)},
        {
            "name": "Tempo médio de espera na fila por cliente (Wq)",
            "value": round(Wq, 4),
        },
        {
            "name": f"Probabilidade de ocorrer {n} chegadas em {t}",
            "value": round(P_A_n_in_t(n, t), 4),
        },
        {
            "name": f"Probabilidade de ocorrer {n} atendimentos em {t}",
            "value": round(P_D_n_in_t(n, t), 4),
        },
    ]


@router.post("/mms")
async def mms_solver(request: Request):
    data = await request.json()

    data = await request.json()
    lambdaValue = float(data["lambdaValue"])
    mu = float(data["mu"])
    client_amount = int(data["clientAmount"])
    s = int(data["s"])
    kEl = int(data["kEl"])
    twEl = float(data["twEl"])
    twqEl = float(data["twqEl"])

    try:
        res = mms_metrics(lambdaValue, mu, s, twEl, twqEl, kEl)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    out = [
        {"name": "Taxa de chegada (λ)", "value": lambdaValue},
        {"name": "Taxa de serviço (μ)", "value": mu},
        {"name": "Servidores (s)", "value": s},
        {"name": "Utilização do sistema (ρ)", "value": round(res["rho"], 4)},
        {
            "name": "Probabilidade de 0 clientes no sistema (P0)",
            "value": round(res["P0"], 4),
        },
        {"name": "Probabilidade de esperar (Pw)", "value": round(res["Pw"], 4)},
        {"name": "Média de clientes no sistema (L)", "value": round(res["L"], 4)},
        {"name": "Média de clientes na fila (Lq)", "value": round(res["Lq"], 4)},
        {"name": "Tempo médio no sistema (W)", "value": round(res["W"], 4)},
        {"name": "Tempo médio na fila (Wq)", "value": round(res["Wq"], 4)},
    ]
    if res["P_N_gt_k"] is not None:
        out.append(
            {
                "name": "Probabilidade de N > k (P(N>k))",
                "value": round(res["P_N_gt_k"], 4),
            }
        )
    if res["P_W_gt_t"] is not None:
        out.append(
            {"name": "Probabilidade W > t (P(W>t))", "value": round(res["P_W_gt_t"], 4)}
        )
    if res["P_Wq_gt_t"] is not None:
        out.append(
            {
                "name": "Probabilidade Wq > t (P(Wq>t))",
                "value": round(res["P_Wq_gt_t"], 4),
            }
        )

    return out


@router.post("/mm1k")
async def mm1k_solver(request: Request):
    def P(n):
        return ((1 - p) / (1 - p ** (k + 1))) * (p**n)

    data = await request.json()
    lambda_value = float(data["lambdaValue"])
    mu = float(data["mu"])
    k = int(data["k"])
    client_amount = int(data["clientAmount"])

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
