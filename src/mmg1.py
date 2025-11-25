# src/mmg1.py
from __future__ import annotations


def mg1_core(lmbda: float, mu: float, cv2: float = 1.0) -> dict:
    """
    M/G/1 — Fórmulas de Pollaczek–Khinchine.
    Parâmetros:
      lmbda > 0  (taxa de chegada)
      mu    > 0  (taxa de serviço)
      cv2   >= 0 (coeficiente de variação ao quadrado do tempo de serviço)
    Retorna um dict com: P0, rho, Lq, L, Wq, W, cv2
    Lança ValueError em caso de parâmetros inválidos.
    """
    # validações
    try:
        lmbda = float(lmbda)
        mu = float(mu)
        cv2 = float(cv2)
    except Exception:
        raise ValueError("Parâmetros inválidos (λ, μ, cv2).")

    if lmbda <= 0 or mu <= 0:
        raise ValueError("λ e μ devem ser maiores que zero.")
    if cv2 < 0:
        raise ValueError("cv2 deve ser >= 0.")

    rho = lmbda / mu
    if rho >= 1:
        raise ValueError("Sistema instável (requer ρ = λ/μ < 1).")

    # E[S] e E[S^2]
    ES = 1.0 / mu
    ES2 = (1.0 + cv2) * (ES**2)

    # Pollaczek–Khinchine
    Wq = (lmbda * ES2) / (2.0 * (1.0 - rho))
    Lq = lmbda * Wq
    W = Wq + ES
    L = lmbda * W
    P0 = 1.0 - rho

    return {
        "P0": P0,
        "rho": rho,
        "Lq": Lq,
        "L": L,
        "Wq": Wq,
        "W": W,
        "cv2": cv2,
    }
