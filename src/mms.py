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
    # intensidade por servidor
    rho = lam / (s * mu)
    if rho >= 1.0:
        raise ValueError("Sistema instável (ρ ≥ 1). Use λ < s·μ.")

    a = lam / mu  # tráfego oferecido

    # ---- P0 usando recorrência t_n = a^n / n!  (t_n = t_{n-1} * a / n) ----
    # evita overflow de fatorial/potência
    series = 1.0   # n=0 => t0 = 1
    t = 1.0        # guarda t_n corrente
    if s > 1:
        for n in range(1, s):
            t *= a / n
            series += t
        # t_s = t_{s-1} * a / s
        t_s = t * (a / s)
    else:
        # s == 1
        t_s = a  # a^1/1!
    denom = series + t_s * (1.0 / (1.0 - rho))
    P0 = 1.0 / denom

    # ---- Erlang C (prob de esperar) usando t_s já calculado ----
    Pw = t_s * (s / (s - a)) * P0  # a<s pois rho<1

    # ---- Métricas de fila ----
    Lq = t_s * (rho / ((1.0 - rho) ** 2)) * P0
    Wq = Lq / lam
    L = Lq + a              # clientes em serviço = a
    W = L / lam

    # ---- P(N > k) opcional (recorrência de Pn) ----
    Pn_gt_k = None
    if isinstance(k, int) and k >= 0:
        acc = 0.0
        # P0
        prev = P0  # n=0
        acc += prev
        for n in range(1, k + 1):
            if n <= s - 1:
                prev = prev * (a / n)   # até s-1: multiplica por a/n
            else:
                prev = prev * (a / s)   # para n>=s: multiplica por a/s
            acc += prev
            # proteção numérica: se já acumulou ~1, pode parar cedo
            if acc > 1.0 - 1e-15:
                acc = 1.0
                break
        Pn_gt_k = max(0.0, 1.0 - acc)

    # ---- Probabilidades de espera/tempo ----
    PWq_gt_t = None
    PW_gt_t = None
    beta = s * mu - lam  # taxa efetiva de "descongestionamento" da fila
    if t_wq is not None and t_wq >= 0:
        # P(Wq > t) = Pw * exp(-beta * t)
        PWq_gt_t = Pw * math.exp(-beta * t_wq)
    if t_w is not None and t_w >= 0:
        # W é mistura: sem espera (Exp(mu)) ou com espera (Exp(beta)+Exp(mu))
        alpha = mu
        if abs(beta - alpha) < 1e-12:
            # limite quando beta -> alpha
            PW_gt_t = math.exp(-alpha * t_w)
        else:
            PW_gt_t = (1.0 - Pw) * math.exp(-alpha * t_w) + Pw * (
                (beta * math.exp(-alpha * t_w) - alpha * math.exp(-beta * t_w)) / (beta - alpha)
            )

    return {
        "lambda": lam, "mu": mu, "s": s, "rho": rho,
        "P0": P0, "Pw": Pw, "Lq": Lq, "Wq": Wq, "L": L, "W": W,
        "P_N_gt_k": Pn_gt_k, "P_Wq_gt_t": PWq_gt_t, "P_W_gt_t": PW_gt_t,
    }
