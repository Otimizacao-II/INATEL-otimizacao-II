from .mms import mms_metrics
import os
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
    client_amount = int(data["clientAmount"])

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


# @router.post("/mms")
# async def mms_solver(request: Request):
#     data = await request.json()

#     data = await request.json()
#     lambdaValue = float(data["lambdaValue"])
#     mu = float(data["mu"])
#     client_amount = int(data["clientAmount"])
#     s = int(data["s"])
#     kEl = int(data["kEl"])
#     twEl = float(data["twEl"])
#     twqEl = float(data["twqEl"])

#     try:
#         res = mms_metrics(lambdaValue, mu, s, twEl, twqEl, kEl)
#     except ValueError as e:
#         raise HTTPException(status_code=400, detail=str(e))

#     out = [
#         {"name": "Taxa de chegada (λ)", "value": lambdaValue},
#         {"name": "Taxa de serviço (μ)", "value": mu},
#         {"name": "Servidores (s)", "value": s},
#         {"name": "Utilização do sistema (ρ)", "value": round(res["rho"], 4)},
#         {
#             "name": "Probabilidade de 0 clientes no sistema (P0)",
#             "value": round(res["P0"], 4),
#         },
#         {"name": "Probabilidade de esperar (Pw)", "value": round(res["Pw"], 4)},
#         {"name": "Média de clientes no sistema (L)", "value": round(res["L"], 4)},
#         {"name": "Média de clientes na fila (Lq)", "value": round(res["Lq"], 4)},
#         {"name": "Tempo médio no sistema (W)", "value": round(res["W"], 4)},
#         {"name": "Tempo médio na fila (Wq)", "value": round(res["Wq"], 4)},
#     ]
#     if res["P_N_gt_k"] is not None:
#         out.append(
#             {
#                 "name": "Probabilidade de N > k (P(N>k))",
#                 "value": round(res["P_N_gt_k"], 4),
#             }
#         )
#     if res["P_W_gt_t"] is not None:
#         out.append(
#             {"name": "Probabilidade W > t (P(W>t))", "value": round(res["P_W_gt_t"], 4)}
#         )
#     if res["P_Wq_gt_t"] is not None:
#         out.append(
#             {
#                 "name": "Probabilidade Wq > t (P(Wq>t))",
#                 "value": round(res["P_Wq_gt_t"], 4),
#             }
#         )

#     return out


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


@router.post("/mms")
async def mms_solver(request: Request):
    """
    Espera JSON do front. Aceita chaves:
    - "lambdaValue" OU "lam" OU "lambda"
    - "mu"
    - "s"
    Opcionais: "k" (para P(N>k)), "tw" (para P(W>t)), "twq" (para P(Wq>t))
    Retorna lista de {name, value} para bater com o front atual.
    """
    data = await request.json()

    def _get_first(keys, default=None):
        for k in keys:
            if k in data and data[k] not in (None, ""):
                return data[k]
        return default

    lam = _get_first(["lambdaValue", "lam", "lambda"])
    mu = _get_first(["mu"])
    s = _get_first(["s"])
    k = _get_first(["k"])
    tw = _get_first(["tw"])
    twq = _get_first(["twq"])

    try:
        lam = float(lam)
        mu = float(mu)
        s = int(s)
        k = None if k is None else int(k)
        tw = None if tw is None else float(tw)
        twq = None if twq is None else float(twq)
    except Exception:
        raise HTTPException(
            status_code=400, detail="Parâmetros inválidos no corpo da requisição."
        )

    try:
        res = mms_metrics(lam, mu, s, t_w=tw, t_wq=twq, k=k)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # monta cartões no mesmo estilo do /mm1
    out = [
        {"name": "Taxa de chegada (λ)", "value": lam},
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
