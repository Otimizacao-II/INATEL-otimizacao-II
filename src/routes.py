from .mms import mms_metrics
import os
from fastapi import APIRouter, Request, HTTPException, Query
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
    # aceita "lambdaValue" (padrão do seu front atual)
    lambdaValue = data["lambdaValue"]
    mu = data["mu"]

    if lambdaValue <= 0 or mu <= 0:
        raise HTTPException(status_code=400, detail="λ e μ devem ser maiores que zero.")
    if lambdaValue >= mu:
        raise HTTPException(
            status_code=400, detail="O sistema é instável (λ deve ser menor que μ)."
        )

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


# =============== GET /api/mms (teste rápido via navegador) ===============
@router.get("/api/mms")
def api_mms(
    lam: float = Query(..., description="λ (por minuto)"),
    mu: float = Query(..., description="μ (por minuto, por servidor)"),
    s: int = Query(..., description="nº de servidores"),
    tw: float | None = Query(None, description="t (min) para P(W>t)"),
    twq: float | None = Query(None, description="t (min) para P(Wq>t)"),
    k: int | None = Query(None, description="Para P(N>k)"),
):
    try:
        return mms_metrics(lam, mu, s, t_w=tw, t_wq=twq, k=k)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
