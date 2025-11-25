import os
import math
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from src.mmsk import MMSK
from src.mmsn import MMSN
from .mms import MMS
from src.mmg1 import mg1_core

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
    def P(n_):
        p_ = lambdaValue / mu
        return P0 * (p_ ** n_)

    # Probabilidade de que o número de clientes no sistema seja superior a um certo valor r
    def P_N_gt_r(r):
        return p ** (r + 1)

    # Probabilidade do tempo de espera no sistema (W) > t:
    def P_W_gt_t(t_):
        if t_ < 0:
            raise HTTPException(
                status_code=400,
                detail="O sistema é instável (t deve ser maior ou igual a 0).",
            )
        return math.exp((-mu) * (1 - p) * t_)

    # Probabilidade do tempo de espera na fila (Wq) > t
    def P_Wq_gt_t(t_):
        if t_ < 0:
            raise HTTPException(
                status_code=400,
                detail="O sistema é instável (t deve ser maior ou igual a 0).",
            )
        return p * math.exp((-mu) * (1 - p) * t_)

    # Número médio de clientes no sistema (L)
    L = lambdaValue / (mu - lambdaValue)

    # Número médio de clientes na fila (Lq)
    Lq = (lambdaValue ** 2) / (mu * (mu - lambdaValue))

    # Tempo médio gasto no sistema por cliente (W)
    W = 1 / (mu - lambdaValue)

    # Tempo médio de espera na fila por cliente (Wq)
    Wq = lambdaValue / (mu * (mu - lambdaValue))

    # Probabilidade de ocorrer n chegadas em um intervalo de tempo t
    def P_A_n_in_t(n_, t_):
        if n_ < 0:
            raise HTTPException(
                status_code=400,
                detail="O número de chegadas deve ser maior ou igual a 0.",
            )
        if t_ < 0:
            raise HTTPException(
                status_code=400,
                detail="O tempo deve ser maior ou igual a 0.",
            )
        return math.exp(-lambdaValue * t_) * ((lambdaValue * t_) ** n_) / math.factorial(n_)

    def P_D_n_in_t(n_, t_):
        if n_ < 0:
            raise HTTPException(
                status_code=400,
                detail="O número de atendimentos deve ser maior ou igual a 0.",
            )
        if t_ < 0:
            raise HTTPException(
                status_code=400,
                detail="O tempo deve ser maior ou igual a 0.",
            )
        return math.exp(-mu * t_) * ((mu * t_) ** n_) / math.factorial(n_)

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
    lambdaValue = float(data["lambdaValue"])
    mu = float(data["mu"])
    n = int(data["clientAmount"])
    t = float(data["time"])
    s = int(data["s"])
    k = int(data["k"])

    mms = MMS(lambdaValue, mu, s)

    return [
        {"name": "Taxa de ocupação (ρ)", "value": round(mms.ρ, 4)},
        {
            "name": "Probabilidade de 0 clientes no sistema (P0)",
            "value": round(mms.P0, 4),
        },
        {
            "name": f"Probabilidade de haver {n} clientes no sistema (P{n})",
            "value": round(mms.P(n), 4),
        },
        {
            "name": f"Probabilidade do tempo de espera no sistema (W > {t})",
            "value": round(mms.P_W_gt_t(t), 4),
        },
        {
            "name": f"Probabilidade do tempo de espera na fila (Wq > {t})",
            "value": round(mms.P_Wq_gt_t(t), 4),
        },
        {"name": "Número médio de clientes na fila (Lq)", "value": round(mms.Lq(), 4)},
        {
            "name": "Tempo médio de espera na fila por cliente (Wq)",
            "value": round(mms.Wq(), 4),
        },
        {"name": "Número médio de clientes no sistema (L)", "value": round(mms.L(), 4)},
        {
            "name": "Tempo médio gasto no sistema por cliente (W)",
            "value": round(mms.W(), 4),
        },
        {
            "name": f"Probabilidade de haver mais que {n} clientes no sistema P(N > {n})",
            "value": round(mms.P_N_gt_n(n), 4),
        },
    ]


@router.post("/mm1k")
async def mm1k_solver(request: Request):
    def P(n_):
        return ((1 - p) / (1 - p ** (k + 1))) * (p ** n_)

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


@router.post("/mm1n")
async def mm1n_solver(request: Request):
    data = await request.json()
    lambda_value = float(data["lambdaValue"])
    mu = float(data["mu"])

    # aceita N em "N", "population" ou "n" (compat)
    N_raw = data.get("N", None)
    if N_raw is None:
        N_raw = data.get("population", None)
    if N_raw is None:
        N_raw = data.get("n", None)
    if N_raw is None:
        raise HTTPException(status_code=400, detail="Informe N (ou population).")
    N = int(N_raw)

    if lambda_value <= 0 or mu <= 0:
        raise HTTPException(status_code=400, detail="λ e μ devem ser maiores que zero.")
    if N <= 0:
        raise HTTPException(status_code=400, detail="N deve ser maior que zero.")

    ratio = (lambda_value / mu)

    # coeficientes não normalizados c_n (c0=1; c_n = c_{n-1} * (N-(n-1)) * (λ/μ))
    coeff = [1.0]
    for n in range(1, N + 1):
        coeff.append(coeff[-1] * (N - (n - 1)) * ratio)

    normalizer = sum(coeff)
    if normalizer <= 0:
        raise HTTPException(status_code=500, detail="Falha na normalização das probabilidades.")

    P0 = 1.0 / normalizer
    P = [P0 * c for c in coeff]

    L = sum(n * P[n] for n in range(N + 1))
    busy = 1.0 - P0          # servidor ocupado (ρ)
    Lq = L - busy
    lambda_eff = lambda_value * (N - L)

    if lambda_eff <= 0:
        W = 0.0
        Wq = 0.0
    else:
        W = L / lambda_eff
        Wq = Lq / lambda_eff

    results = [
        {"name": "Taxa de chegada (λ)", "value": lambda_value},
        {"name": "Taxa de serviço (μ)", "value": mu},
        {"name": "População total (N)", "value": N},
        {"name": "Probabilidade de 0 clientes no sistema (P0)", "value": round(P0, 6)},
        {"name": "Média de clientes no sistema (L)", "value": round(L, 4)},
        {"name": "Média de clientes na fila (Lq)", "value": round(Lq, 4)},
        {"name": "Taxa efetiva de chegada (λe)", "value": round(lambda_eff, 4)},
        {"name": "Tempo médio no sistema (W)", "value": round(W, 4)},
        {"name": "Tempo médio de espera na fila (Wq)", "value": round(Wq, 4)},
    ]

    # Se veio clientAmount e for > 0 (evita duplicar P0), retorna P(n)
    if "clientAmount" in data:
        try:
            n_spec = int(data["clientAmount"])
            if 0 < n_spec <= N:
                results.append({
                    "name": f"Probabilidade de {n_spec} cliente(s) no sistema (P{n_spec})",
                    "value": round(P[n_spec], 6)
                })
        except Exception:
            pass

    return results


@router.post("/mmsk")
async def mmsk(request: Request):
    data = await request.json()
    lambdaValue = float(data["lambdaValue"])
    mu = float(data["mu"])
    n = int(data["clientAmount"])
    t = float(data["time"])
    s = int(data["s"])
    k = int(data["k"])
    N = int(data["N"])

    mmsk = MMSK(lambdaValue, mu, s, k)

    return [
        {"name": "Probabilidade de haver 0 cliente no sistema", "value": round(mmsk.P0, 4)},
        {
            "name": f"Probabilidade de haver {n} cliente(s) no sistema",
            "value": round(mmsk.calc_P(n), 4),
        },
        {"name": "Número médio de clientes na fila", "value": round(mmsk.calc_Lq(), 4)},
        {"name": "Tempo médio de espera na fila", "value": round(mmsk.calc_Wq(), 4)},
        {"name": "Número médio de clientes no sistema", "value": round(mmsk.calc_L(), 4)},
        {"name": "Tempo médio gasto no sistema", "value": round(mmsk.calc_W(), 4)},
    ]


@router.post("/mmsn")
async def mmsn(request: Request):
    data = await request.json()
    lambdaValue = float(data["lambdaValue"])
    mu = float(data["mu"])
    n = int(data["clientAmount"])
    t = float(data["time"])
    s = int(data["s"])
    k = int(data["k"])
    N = int(data["N"])

    mmsn = MMSN(lambdaValue, mu, s, N)

    return [
        {"name": "Probabilidade de haver 0 cliente no sistema P(0)", "value": round(mmsn.P0, 4)},
        {
            "name": f"Probabilidade de haver {n} cliente(s) no sistema P({n})",
            "value": round(mmsn.calc_P(n), 4),
        },
        {"name": "Número médio de clientes na fila (Lq)", "value": round(mmsn.calc_Lq(), 4)},
        {"name": "Tempo médio de espera na fila (Wq)", "value": round(mmsn.calc_Wq(), 4)},
        {"name": "Número médio de clientes no sistema (L)", "value": round(mmsn.calc_L(), 4)},
        {"name": "Tempo médio gasto no sistema (W)", "value": round(mmsn.calc_W(), 4)},
    ]


@router.post("/mg1")
async def mg1_solver(request: Request):
    """
    M/G/1 — Pollaczek–Khinchine
    Entradas (JSON):
      - lambdaValue (λ > 0)
      - mu (μ > 0)
      - cv2 (opcional) -> coeficiente de variação ao quadrado do tempo de serviço
    Saídas: P0, ρ, Lq, L, Wq, W e o CV² utilizado (mesmo formato de lista de cards).
    """
    data = await request.json()
    return _mg1_from_payload(data)

def _mg1_from_payload(data: dict):
    # extrai lambda e mu
    try:
        lmbda = float(str(data.get("lambdaValue", "")).strip())
        mu = float(str(data.get("mu", "")).strip())
    except Exception:
        raise HTTPException(status_code=400, detail="Parâmetros λ (lambdaValue) e μ (mu) inválidos.")

    # cv2 é opcional (default 1.0). Se vier vazio, usa 1.0.
    cv2_raw = data.get("cv2", None)
    cv2 = 1.0 if cv2_raw is None or str(cv2_raw).strip() == "" else float(str(cv2_raw).strip())

    # chama a lógica isolada
    try:
        res = mg1_core(lmbda, mu, cv2)
    except ValueError as e:
        # converte erros de validação em HTTP 400
        raise HTTPException(status_code=400, detail=str(e))

    # formata no mesmo padrão do front (lista de cards)
    return [
        {"name": "Taxa de chegada (λ)", "value": lmbda},
        {"name": "Taxa de serviço (μ)", "value": mu},
        {"name": "Coef. de variação ao quadrado (CV²)", "value": round(res["cv2"], 4)},
        {"name": "Probabilidade de 0 clientes no sistema (P0)", "value": round(res["P0"], 4)},
        {"name": "Taxa de ocupação (ρ)", "value": round(res["rho"], 4)},
        {"name": "Número médio de clientes na fila (Lq)", "value": round(res["Lq"], 4)},
        {"name": "Número médio de clientes no sistema (L)", "value": round(res["L"], 4)},
        {"name": "Tempo médio de espera na fila (Wq)", "value": round(res["Wq"], 4)},
        {"name": "Tempo médio no sistema (W)", "value": round(res["W"], 4)},
    ]
