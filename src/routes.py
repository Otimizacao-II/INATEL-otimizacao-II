import os
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import math
from .mms import MMS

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
        return math.exp(-mu * (1 - p) * t)

    # Probabilidade do tempo de espera na fila (Wq) > t
    def P_Wq_gt_t(t):
        if t < 0:
            raise HTTPException(
                status_code=400,
                detail="O sistema é instável (t deve ser maior ou igual a 0).",
            )
        return p * math.exp(-mu * (1 - p) * t)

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
        if t < 0 or n < 0:
            raise HTTPException(
                status_code=400, detail="t e n devem ser maiores ou iguais a zero."
            )
        return math.exp(-lambdaValue * t) * ((lambdaValue * t) ** n) / math.factorial(n)

    # Probabilidade de ocorrer n atendimentos em um intervalo de tempo t
    def P_D_n_in_t(n, t):
        if t < 0 or n < 0:
            raise HTTPException(
                status_code=400, detail="t e n devem ser maiores ou iguais a zero."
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
        {"name": "Número médio de clientes na fila (Lq)", "value": round(Lq, 4)},
        {
            "name": "Tempo médio de espera na fila por cliente (Wq)",
            "value": round(Wq, 4),
        },
        {"name": "Número médio de clientes no sistema (L)", "value": round(L, 4)},
        {
            "name": "Tempo médio gasto no sistema por cliente (W)",
            "value": round(W, 4),
        },
        {
            "name": f"Probabilidade de ocorrer {n} chegadas em {t} unidades de tempo",
            "value": round(P_A_n_in_t(n, t), 4),
        },
        {
            "name": f"Probabilidade de ocorrer {n} atendimentos em {t} unidades de tempo",
            "value": round(P_D_n_in_t(n, t), 4),
        },
    ]


@router.post("/mms")
async def mms_solver(request: Request):
    data = await request.json()
    lambdaValue = float(data["lambdaValue"])
    mu = float(data["mu"])
    s = int(data["s"])
    n = int(data["clientAmount"])
    t = float(data["time"])

    if lambdaValue <= 0 or mu <= 0:
        raise HTTPException(status_code=400, detail="λ e μ devem ser maiores que zero.")
    if s <= 1:
        raise HTTPException(
            status_code=400,
            detail="s deve ser maior que 1 (se s=1, utilize o método MM1).",
        )
    if lambdaValue >= s * mu:
        raise HTTPException(
            status_code=400, detail="Sistema instável: λ deve ser menor que s·μ."
        )

    mms = MMS(lambdaValue, mu, s)

    return [
        {"name": "Taxa de chegada (λ)", "value": lambdaValue},
        {"name": "Taxa de serviço (μ)", "value": mu},
        {"name": "Número de servidores (s)", "value": s},
        {"name": "Probabilidade de 0 clientes no sistema (P0)", "value": round(mms.P0, 4)},
        {"name": "Taxa de ocupação (ρ)", "value": round(mms.ρ, 4)},
        {"name": f"Probabilidade de {n} cliente(s) no sistema (P{n})", "value": round(mms.P_n(n), 4)},
        {"name": f"Probabilidade do tempo de espera no sistema (W > {t})", "value": round(mms.P_W_gt_t(t), 4)},
        {"name": f"Probabilidade do tempo de espera na fila (Wq > {t})", "value": round(mms.P_Wq_gt_t(t), 4)},
        {"name": "Número médio de clientes na fila (Lq)", "value": round(mms.Lq(), 4)},
        {"name": "Tempo médio de espera na fila por cliente (Wq)", "value": round(mms.Wq(), 4)},
        {"name": "Número médio de clientes no sistema (L)", "value": round(mms.L(), 4)},
        {"name": "Tempo médio gasto no sistema por cliente (W)", "value": round(mms.W(), 4)},
        {"name": f"Probabilidade de haver mais que {n} clientes no sistema P(N > {n})", "value": round(mms.P_N_gt_n(n), 4)},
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
        {"name": "Tempo médio de espera na fila por cliente (Wq)", "value": round(Wq, 4)},
    ]


@router.post("/mm1n")
@router.post("/mm1n")
async def mm1n_solver(request: Request):
    data = await request.json()
    lambda_value = float(data.get("lambdaValue", 0))
    mu = float(data.get("mu", 0))
    N = int(data.get("population", 0))
    client_amount = int(data.get("clientAmount", 0))

    if lambda_value <= 0 or mu <= 0:
        raise HTTPException(status_code=400, detail="λ e μ devem ser maiores que zero.")
    if N <= 0:
        raise HTTPException(status_code=400, detail="N (tamanho da população) deve ser maior que zero.")
    if client_amount < 0:
        raise HTTPException(status_code=400, detail="Qtd. de clientes (n) deve ser >= 0.")

    # Cadeia nascimento-morte M/M/1/N:
    # λ_n = (N - n) * λ, μ_n = μ
    ratio = lambda_value / mu

    # coeficientes não normalizados c_n
    coeff = [1.0]
    for n in range(1, N + 1):
        coeff.append(coeff[-1] * (N - (n - 1)) * ratio)

    normalizer = sum(coeff)
    if normalizer <= 0:
        raise HTTPException(status_code=500, detail="Falha na normalização das probabilidades.")

    p0 = 1.0 / normalizer
    P = [p0 * c for c in coeff]

    # métricas principais
    L = sum(n * P[n] for n in range(N + 1))
    busy = 1.0 - p0                # ocupação do técnico (ρ)
    Lq = L - busy                  # clientes esperando (exclui o em serviço)
    lambda_bar = lambda_value * (N - L)   # throughput efetivo

    if lambda_bar <= 0:
        W = 0.0
        Wq = 0.0
    else:
        W = L / lambda_bar
        Wq = Lq / lambda_bar

    # proporção de tempo que uma máquina opera (item d)
    machine_operating = (N - L) / N

    results = [
        {"name": "Taxa de chegada (λ)", "value": lambda_value},
        {"name": "Taxa de serviço (μ)", "value": mu},
        {"name": "Tamanho da população (N)", "value": N},
        {"name": "Probabilidade de 0 clientes no sistema (P0)", "value": round(p0, 4)},
        {"name": "Taxa de ocupação (ρ)", "value": round(busy, 4)},
        {"name": "Média de clientes no sistema (L)", "value": round(L, 4)},
        {"name": "Média de clientes na fila (Lq)", "value": round(Lq, 4)},
        {"name": "Tempo médio gasto no sistema por cliente (W)", "value": round(W, 4)},
        {"name": "Tempo médio de espera na fila por cliente (Wq)", "value": round(Wq, 4)},
        {"name": "Proporção de tempo que cada máquina opera", "value": round(machine_operating, 4)},
    ]

    # só mostra P(n) se n > 0 (evita duplicar P0)
    if 0 < client_amount <= N:
        results.append({
            "name": f"Probabilidade de {client_amount} cliente(s) no sistema (P{client_amount})",
            "value": round(P[client_amount], 4)
        })

    return results
