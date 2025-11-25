import os
import math
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from src.mmsk import MMSK
from src.mmsn import MMSN
from .mms import MMS
from src.mmg1 import mg1_core
from .no_interruption import NoInterruption
from .with_interruption import WithInterruption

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
        # {
        #     "name": f"Probabilidade de ocorrer {n} chegadas em {t}",
        #     "value": round(P_A_n_in_t(n, t), 4),
        # },
        # {
        #     "name": f"Probabilidade de ocorrer {n} atendimentos em {t}",
        #     "value": round(P_D_n_in_t(n, t), 4),
        # },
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
        {
            "name": "Probabilidade de haver 0 cliente no sistema",
            "value": round(mmsk.P0, 4),
        },
        {
            "name": f"Probabilidade de haver {n} cliente(s) no sistema",
            "value": round(mmsk.calc_P(n), 4),
        },
        {"name": "Número médio de clientes na fila", "value": round(mmsk.calc_Lq(), 4)},
        {"name": "Tempo médio de espera na fila", "value": round(mmsk.calc_Wq(), 4)},
        {
            "name": "Número médio de clientes no sistema",
            "value": round(mmsk.calc_L(), 4),
        },
        {"name": "Tempo médio gasto no sistema", "value": round(mmsk.calc_W(), 4)},
    ]


@router.post("/mm1n")
async def mm1n_solver(request: Request):
    data = await request.json()
    lambda_value = float(data["lambdaValue"])
    mu = float(data["mu"])
    N = int(data["N"])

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
    W = L / lambda_eff if lambda_eff > 0 else 0.0
    Wq = Lq / lambda_eff if lambda_eff > 0 else 0.0

    return [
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
        {
            "name": "Probabilidade de haver 0 cliente no sistema P(0)",
            "value": round(mmsn.P0, 4),
        },
        {
            "name": f"Probabilidade de haver {n} cliente(s) no sistema P({n})",
            "value": round(mmsn.calc_P(n), 4),
        },
        {
            "name": "Número médio de clientes na fila (Lq)",
            "value": round(mmsn.calc_Lq(), 4),
        },
        {
            "name": "Tempo médio de espera na fila (Wq)",
            "value": round(mmsn.calc_Wq(), 4),
        },
        {
            "name": "Número médio de clientes no sistema (L)",
            "value": round(mmsn.calc_L(), 4),
        },
        {"name": "Tempo médio gasto no sistema (W)", "value": round(mmsn.calc_W(), 4)},
    ]


@router.post("/with-interruption")
async def with_interruption_solver(request: Request):
    data = await request.json()
    lambdaValue = float(data["lambdaValue"])
    mu = float(data["mu"])
    s = int(data["s"])
    k = int(data["k"])
    if data["lambdaValue1"]:
        lambda1 = float(data["lambdaValue1"])
    else :
        lambda1 = 0.0
    if data["lambdaValue2"]:
        lambda2 = float(data["lambdaValue2"])
    else :
        lambda2 = 0.0
    if data["lambdaValue3"]:
        lambda3 = float(data["lambdaValue3"])
    else :
        lambda3 = 0.0
    if data["lambdaValue4"]:
        lambda4 = float(data["lambdaValue4"])
    else :
        lambda4 = 0.0

    with_interruption = WithInterruption(
        lambdaValue, mu, s, k, lambda1, lambda2, lambda3, lambda4
    )

    lambdas = [lambda1, lambda2, lambda3, lambda4]
    results = []

    for i, value in enumerate(lambdas):
        if value > 0:
            k_class = i + 1

            results.append(
                {
                    "name": f"Tempo médio no sistema (W{k_class}) da classe {k_class}",
                    "value": round(with_interruption.calc_W(k_class), 4),
                }
            )

            results.append(
                {
                    "name": f"Número médio no sistema (L{k_class}) da classe {k_class}",
                    "value": round(with_interruption.calc_L(k_class), 4),
                }
            )

            results.append(
                {
                    "name": f"Tempo médio na fila (Wq{k_class}) da classe {k_class}",
                    "value": round(with_interruption.calc_Wq(k_class), 4),
                }
            )

            results.append(
                {
                    "name": f"Número médio na fila (Lq{k_class}) da classe {k_class}",
                    "value": round(with_interruption.calc_Lq(k_class), 4),
                }
            )
    return results


@router.post("/no-interruption")
async def no_interruption_solver(request: Request):
    data = await request.json()
    lambdaValue = float(data["lambdaValue"])
    mu = float(data["mu"])
    s = int(data["s"])
    k = int(data["k"])
    lambda1 = float(data["lambdaValue1"])
    lambda2 = float(data["lambdaValue2"])
    lambda3 = float(data["lambdaValue3"])
    lambda4 = float(data["lambdaValue4"])

    no_interruption = NoInterruption(
        lambdaValue, mu, s, k, lambda1, lambda2, lambda3, lambda4
    )

    lambdas = [lambda1, lambda2, lambda3, lambda4]
    results = []

    for i, value in enumerate(lambdas):
        if value > 0:
            k_class = i + 1

            results.append(
                {
                    "name": f"Tempo médio no sistema (W{k_class}) da classe {k_class}",
                    "value": round(no_interruption.calc_W(k_class), 4),
                }
            )

            results.append(
                {
                    "name": f"Número médio no sistema (L{k_class}) da classe {k_class}",
                    "value": round(no_interruption.calc_L(k_class), 4),
                }
            )

            results.append(
                {
                    "name": f"Tempo médio na fila (Wq{k_class}) da classe {k_class}",
                    "value": round(no_interruption.calc_Wq(k_class), 4),
                }
            )

            results.append(
                {
                    "name": f"Número médio na fila (Lq{k_class}) da classe {k_class}",
                    "value": round(no_interruption.calc_Lq(k_class), 4),
                }
            )

    return results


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
