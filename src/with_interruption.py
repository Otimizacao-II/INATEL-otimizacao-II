import math

class WithInterruption:
    """
    Prioridades COM interrupção.
    - s=1: fórmulas fechadas por classe k (preemptive-resume) com serviço exponencial (μ).
            W_k = (1/μ) / [(1 - sum_{i<k} ρ_i) (1 - sum_{i≤k} ρ_i)]
    - s=2: mantém a sua implementação existente (slide), e propaga W_k recursivamente.
    Também expõe L_cum(k) e Lq_cum(k) (acumulados até a classe k).
    """
    def __init__(self, λ, μ, s, k, λ1=0, λ2=0, λ3=0, λ4=0):
        self.λ = λ
        self.μ = μ
        self.s = s
        self.k = k
        # guarda apenas classes > 0 na ordem
        self.lambdas = [λ1, λ2, λ3, λ4]

    # -------- s = 1 (preemptive-resume) --------
    def _calc_W_s1(self, k: int) -> float:
        μ = self.μ
        ρs = [(lam / μ) for lam in self.lambdas if lam > 0]

        if k < 1 or k > len(ρs):
            return 0.0

        sum_before = sum(ρs[:k-1])     # Σ_{i<k} ρ_i
        sum_upto   = sum(ρs[:k])       # Σ_{i≤k} ρ_i

        denom = (1.0 - sum_before) * (1.0 - sum_upto)
        if denom <= 0:
            raise ValueError("Sistema instável para s = 1 (denominador ≤ 0).")

        return (1.0 / μ) / denom

    # -------- s = 2 (mantém sua lógica) --------
    def _calc_s2_P0(self, λ_total: float) -> float:
        μ = self.μ
        s = 2
        a = λ_total / μ
        ρ = λ_total / (s * μ)

        soma = 0.0
        soma += (a ** 0) / math.factorial(0)
        soma += (a ** 1) / math.factorial(1)
        soma += (a ** 2) / (2 * (1 - ρ))
        return 1.0 / soma

    def _calc_W_s2(self, k: int) -> float:
        lambdas = [lam for lam in self.lambdas if lam > 0]
        if k < 1 or k > len(lambdas):
            return 0.0

        μ = self.μ
        s = 2
        λ_total = sum(lambdas)
        ρ = λ_total / (s * μ)
        if ρ >= 1:
            raise ValueError("Sistema instável para s = 2.")

        P0 = self._calc_s2_P0(λ_total)

        # Lq1 (do slide fornecido)
        Lq1 = (P0 * (λ_total / μ) ** 2 * ρ) / (2.0 * (1.0 - ρ) ** 2)

        λ1 = lambdas[0]
        L1 = Lq1 + (λ1 / μ)
        W1 = L1 / λ1
        if k == 1:
            return W1

        Ws = {1: W1}

        # para i≥2, usar construção cumulativa do slide
        for i in range(2, k + 1):
            λi = lambdas[i - 1]
            λ_sum = sum(lambdas[:i])

            # tempo médio "misto" dos i primeiros
            W_mix = 1.0 / (μ - λ_sum)

            # decompõe W_mix em combinação pelas classes anteriores
            num = sum(lambdas[j - 1] * Ws[j] for j in range(1, i))
            Ws[i] = (λ_sum * W_mix - num) / λi

        return Ws[k]

    # -------- APIs públicas por classe --------
    def calc_W(self, k: int) -> float:
        if k < 1 or k > 4 or (k <= len(self.lambdas) and self.lambdas[k - 1] <= 0):
            return 0.0

        if self.s == 1:
            return self._calc_W_s1(k)
        if self.s == 2:
            return self._calc_W_s2(k)
        raise ValueError("Somente s = 1 ou s = 2 implementados para prioridades com interrupção.")

    def calc_Wq(self, k: int) -> float:
        W = self.calc_W(k)
        return W - (1.0 / self.μ) if W > 0 else 0.0

    # -------- valores por classe (não cumulativos: λ_k * W_k) --------
    def calc_L(self, k: int) -> float:
        if k < 1 or k > 4:
            return 0.0
        λk = self.lambdas[k - 1]
        if λk <= 0:
            return 0.0
        return λk * self.calc_W(k)

    def calc_Lq(self, k: int) -> float:
        if k < 1 or k > 4:
            return 0.0
        λk = self.lambdas[k - 1]
        if λk <= 0:
            return 0.0
        return λk * self.calc_Wq(k)

    # -------- NOVO: métricas CUMULATIVAS até a classe k --------
    def L_cum(self, k: int) -> float:
        """
        L_k acumulado (até a classe k):
        L_k = (λ1 + ... + λk) * W_k
        """
        if k < 1 or k > 4:
            return 0.0
        λ_sum = sum(l for l in self.lambdas[:k] if l > 0)
        if λ_sum <= 0:
            return 0.0
        return λ_sum * self.calc_W(k)

    def Lq_cum(self, k: int) -> float:
        """
        Lq_k acumulado (até a classe k):
        Lq_k = L_k - (λ1 + ... + λk)/μ
        """
        if k < 1 or k > 4:
            return 0.0
        λ_sum = sum(l for l in self.lambdas[:k] if l > 0)
        if λ_sum <= 0:
            return 0.0
        return self.L_cum(k) - (λ_sum / self.μ)
