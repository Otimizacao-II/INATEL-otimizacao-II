import math


class WithInterruption:
    def __init__(self, λ, μ, s, k, λ1=0, λ2=0, λ3=0, λ4=0):
        self.λ = λ
        self.μ = μ
        self.s = s
        self.k = k
        self.λ1 = λ1
        self.λ2 = λ2
        self.λ3 = λ3
        self.λ4 = λ4

    def _mm_s_W(self, λ_total: float) -> float:
        """
        Calcula o tempo médio no sistema W de uma fila M/M/s.
        Funciona para qualquer s ≥ 1.
        """
        s = self.s
        μ = self.μ

        if λ_total <= 0:
            return 0.0

        ρ = λ_total / (s * μ)
        if ρ >= 1:
            raise ValueError("Sistema instável: λ_total >= s * μ")

        a = λ_total / μ

        soma = sum((a ** n) / math.factorial(n) for n in range(s))
        soma += (a ** s) / (math.factorial(s) * (1 - ρ))
        P0 = 1 / soma

        Lq = (P0 * (a ** s) * ρ) / (math.factorial(s) * (1 - ρ) ** 2)

        L = Lq + (λ_total / μ)
        W = L / λ_total
        return W

    def _compute_Ws_s_greater_1(self):
        """
        Calcula W_k para todas as classes quando s >= 2,
        usando a propriedade do M/M/s agregado.
        """
        lambdas = [self.λ1, self.λ2, self.λ3, self.λ4]
        lams = [lam for lam in lambdas if lam > 0]
        K = len(lams)

        if K == 0:
            return []

        Ws = [None] * (K + 1) 

        λ1 = lams[0]
        Ws[1] = self._mm_s_W(λ1)

        for m in range(2, K + 1):
            λ_sum = sum(lams[:m])
            W_mix = self._mm_s_W(λ_sum)

            num_prev = sum(lams[i - 1] * Ws[i] for i in range(1, m))
            λ_m = lams[m - 1]

            Ws[m] = (λ_sum * W_mix - num_prev) / λ_m

        return Ws

    def calc_W(self, k):
        """Tempo médio no sistema da classe k"""
        s = self.s
        μ = self.μ
        lambdas = [self.λ1, self.λ2, self.λ3, self.λ4]

        if k < 1 or k > 4 or lambdas[k - 1] <= 0:
            return 0.0

        if s == 1:
            ρs = [lam / μ for lam in lambdas]

            sum_before = sum(ρs[i] for i in range(k - 1))
            sum_upto = sum(ρs[i] for i in range(k))

            denom = (1 - sum_before) * (1 - sum_upto)
            if denom <= 0:
                raise ValueError("Sistema instável (s=1).")

            return (1 / μ) / denom

        Ws = self._compute_Ws_s_greater_1()
        if k >= len(Ws):
            return 0.0
        return Ws[k]

    def calc_Wq(self, k):
        W = self.calc_W(k)
        return W - (1 / self.μ) if W > 0 else 0.0

    def calc_L(self, k):
        lambdas = [self.λ1, self.λ2, self.λ3, self.λ4]
        λk = lambdas[k - 1]
        if λk <= 0:
            return 0.0
        Wk = self.calc_W(k)
        return λk * Wk

    def calc_Lq(self, k):
        lambdas = [self.λ1, self.λ2, self.λ3, self.λ4]
        λk = lambdas[k - 1]
        if λk <= 0:
            return 0.0
        return λk * self.calc_Wq(k)
