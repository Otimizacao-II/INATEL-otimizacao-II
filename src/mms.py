# src/mms.py
import math

def mms_metrics(
    lam: float,
    mu: float,
    s: int,
    t_w: float | None = None,
    t_wq: float | None = None,
    k: int | None = None,
):
    if lam <= 0 or mu <= 0 or s < 1:
        raise ValueError("Parâmetros inválidos: λ>0, μ>0, s≥1.")
    rho = lam / (s * mu)
    if rho >= 1:
        raise ValueError("Sistema instável (ρ ≥ 1). Use λ < s·μ.")

    a = lam / mu  # tráfego oferecido

    # P0
    series = sum((a**n) / math.factorial(n) for n in range(s))
    tail = (a**s) / math.factorial(s) * (1.0 / (1.0 - rho))
    P0 = 1.0 / (series + tail)

    # Erlang C (prob de esperar)
    Pw = ((a**s) / math.factorial(s)) * (s / (s - a)) * P0

    # Lq, Wq, L, W
    Lq = P0 * ((a**s) / math.factorial(s)) * (rho / ((1 - rho) ** 2))
    Wq = Lq / lam
    L = Lq + a
    W = L / lam

    # P(N > k) opcional
    Pn_gt_k = None
    if k is not None and k >= 0:
        acc = 0.0
        for n in range(k + 1):
            if n < s:
                Pn = (a**n) / math.factorial(n) * P0
            else:
                Pn = (a**n) / (math.factorial(s) * (s ** (n - s))) * P0
            acc += Pn
        Pn_gt_k = max(0.0, 1.0 - acc)

    # P(Wq > t) e P(W > t)
    PWq_gt_t = None
    PW_gt_t = None
    beta = s * mu - lam
    if t_wq is not None and t_wq >= 0:
        PWq_gt_t = Pw * math.exp(-beta * t_wq)
    if t_w is not None and t_w >= 0:
        alpha = mu
        if abs(beta - alpha) < 1e-12:
            PW_gt_t = math.exp(-alpha * t_w)
        else:
            PW_gt_t = (1 - Pw) * math.exp(-alpha * t_w) + Pw * (
                (beta * math.exp(-alpha * t_w) - alpha * math.exp(-beta * t_w)) / (beta - alpha)
            )

    return {
        "lambda": lam, "mu": mu, "s": s, "rho": rho,
        "P0": P0, "Pw": Pw, "Lq": Lq, "Wq": Wq, "L": L, "W": W,
        "P_N_gt_k": Pn_gt_k, "P_Wq_gt_t": PWq_gt_t, "P_W_gt_t": PW_gt_t,
    }
