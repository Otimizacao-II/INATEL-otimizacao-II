import math

def mms_erlang_c_waiting(lam: float, mu: float, s: int):
    """
    Estatísticas de espera do M/M/s (FCFS, trabalho-conservativo):
    Retorna (P0, P_wait, Wq, W).
    W = Wq + 1/mu
    Wq = P_wait / (s*mu - lam)
    """
    if lam < 0 or mu <= 0 or s < 1:
        raise ValueError("Parâmetros inválidos em mms_erlang_c_waiting().")
    rho = lam / (s * mu)
    if rho >= 1:
        raise ValueError("Sistema instável em M/M/s: ρ ≥ 1.")

    a = lam / mu
    sum_terms = 0.0
    for n in range(s):
        sum_terms += (a ** n) / math.factorial(n)
    term_s = (a ** s) / (math.factorial(s) * (1.0 - rho))
    P0 = 1.0 / (sum_terms + term_s)

    P_wait = term_s * P0
    Wq = P_wait / (s * mu - lam)
    W = Wq + 1.0 / mu
    return P0, P_wait, Wq, W


class WithInterruption:
    """
    Prioridades COM interrupção (preemptive-resume), até 4 classes.

    - s = 1: fórmulas fechadas por classe (exponencial), clássicas.
      W_k = (1/μ) / [(1 - Σ_{i<k} ρ_i)(1 - Σ_{i≤k} ρ_i)]

    - s = 2: usa M/M/2 (Erlang C) para obter a média bar{W}_{1..i} do sistema
      com λ_{≤i}, e resolve W_i por mistura:
        bar{W}_{1..i} = (Σ_{j=1..i} λ_j W_j) / λ_{≤i}
        ⇒ W_i = (λ_{≤i} * bar{W}_{1..i} - Σ_{j<i} λ_j W_j) / λ_i

      Cumulativos para bater gabarito:
        L_cum(i)  = λ_{≤i} * bar{W}_{1..i}
        Lq_cum(i) = L_cum(i) - λ_{≤i} / μ
    """

    def __init__(self, λ, μ, s, k, λ1=0, λ2=0, λ3=0, λ4=0):
        self.λ = float(λ)
        self.μ = float(μ)
        self.s = int(s)
        self.k = int(k)
        # mantém ordem das classes; ignora não-positivas ao calcular
        self.lambdas = [float(λ1), float(λ2), float(λ3), float(λ4)]

    # --------------------------
    # s = 1 (preemptive-resume)
    # --------------------------
    def _calc_W_s1(self, k: int) -> float:
        mu = self.μ
        # ρ_i = λ_i / μ (apenas classes >0, na ordem)
        rhos = [(lam / mu) for lam in self.lambdas if lam > 0]
        if k < 1 or k > len(rhos):
            return 0.0

        sum_before = sum(rhos[:k-1])   # Σ_{i<k} ρ_i
        sum_upto   = sum(rhos[:k])     # Σ_{i≤k} ρ_i

        denom = (1.0 - sum_before) * (1.0 - sum_upto)
        if denom <= 0:
            raise ValueError("Sistema instável para s = 1 (denominador ≤ 0).")
        return (1.0 / mu) / denom

    # --------------------------
    # s = 2 (preemptive-resume)
    # --------------------------
    def _calc_Ws_s2(self):
        """
        Calcula e memoiza os W_k individuais (por classe) para s=2,
        usando a identidade de mistura com bar{W}_{1..i} de M/M/2.
        Retorna dict {k: W_k}.
        """
        lambdas = [lam for lam in self.lambdas if lam > 0]
        ncls = len(lambdas)
        Ws = {}

        if ncls == 0:
            return Ws

        # Classe 1: com apenas λ1 no sistema, bar{W}_{1} = W_1 de M/M/2(λ1)
        lam1 = lambdas[0]
        _, _, _, Wbar1 = mms_erlang_c_waiting(lam1, self.μ, 2)
        Ws[1] = Wbar1  # com só classe 1, a média do sistema é o próprio W1

        # Classes 2..n: resolve por mistura usando bar{W}_{1..i} de M/M/2(λ_{≤i})
        for i in range(2, ncls + 1):
            lam_sum = sum(lambdas[:i])
            _, _, _, Wbar_i = mms_erlang_c_waiting(lam_sum, self.μ, 2)
            sum_prev = sum(lambdas[j - 1] * Ws[j] for j in range(1, i))
            Wi = (lam_sum * Wbar_i - sum_prev) / lambdas[i - 1]
            Ws[i] = Wi

        return Ws

    # --------------------------
    # APIs públicas por classe
    # --------------------------
    def calc_W(self, k: int) -> float:
        """
        Retorna W_k (tempo médio no sistema da classe k, NÃO cumulativo).
        """
        if k < 1 or k > 4:
            return 0.0
        lam_k = self.lambdas[k - 1]
        if lam_k <= 0:
            return 0.0

        if self.s == 1:
            return self._calc_W_s1(k)
        elif self.s == 2:
            Ws = self._calc_Ws_s2()
            return Ws.get(k, 0.0)
        else:
            raise ValueError("Somente s = 1 ou s = 2 implementados.")

    def calc_Wq(self, k: int) -> float:
        W = self.calc_W(k)
        return W - (1.0 / self.μ) if W > 0 else 0.0

    def calc_L(self, k: int) -> float:
        """
        L_k por classe (não cumulativo): λ_k * W_k.
        Útil se você quiser o L apenas da classe k.
        """
        if k < 1 or k > 4:
            return 0.0
        lam_k = self.lambdas[k - 1]
        if lam_k <= 0:
            return 0.0
        return lam_k * self.calc_W(k)

    def calc_Lq(self, k: int) -> float:
        """
        Lq_k por classe (não cumulativo): λ_k * Wq_k.
        """
        if k < 1 or k > 4:
            return 0.0
        lam_k = self.lambdas[k - 1]
        if lam_k <= 0:
            return 0.0
        return lam_k * self.calc_Wq(k)

    # --------------------------
    # Cumulativos (batem gabarito)
    # --------------------------
    def _lambda_sum_upto(self, k: int) -> float:
        return sum(l for l in self.lambdas[:k] if l > 0)

    def Wbar_cum(self, k: int) -> float:
        """
        bar{W}_{1..k} = média do sistema considerando apenas as k primeiras classes.
        - s=1: coincide com W_k (fechada).
        - s=2: usa M/M/2 com λ_{≤k}.
        """
        if k < 1 or k > 4:
            return 0.0
        lam_sum = self._lambda_sum_upto(k)
        if lam_sum <= 0:
            return 0.0

        if self.s == 1:
            return self._calc_W_s1(k)  # em s=1, bar{W}_{1..k} = W_k
        elif self.s == 2:
            _, _, _, Wbar = mms_erlang_c_waiting(lam_sum, self.μ, 2)
            return Wbar
        else:
            raise ValueError("Somente s = 1 ou s = 2 implementados.")

    def L_cum(self, k: int) -> float:
        """
        L cumulativo até a classe k (como no gabarito):
        L_{1..k} = λ_{≤k} * bar{W}_{1..k}
        """
        lam_sum = self._lambda_sum_upto(k)
        if lam_sum <= 0:
            return 0.0
        return lam_sum * self.Wbar_cum(k)

    def Lq_cum(self, k: int) -> float:
        """
        Lq cumulativo até a classe k:
        Lq_{1..k} = L_{1..k} - λ_{≤k}/μ
        (número médio em serviço = λ/μ)
        """
        lam_sum = self._lambda_sum_upto(k)
        if lam_sum <= 0:
            return 0.0
        return self.L_cum(k) - (lam_sum / self.μ)
