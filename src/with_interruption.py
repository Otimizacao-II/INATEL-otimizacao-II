import math


class WithInterruption:
    def __init__(self, λ, μ, s, k, λ1=0, λ2=0, λ3=0, λ4=0):
        self.λ = λ
        self.μ = μ
        self.s = s
        self.k = k
        self.lambdas = [λ1, λ2, λ3, λ4]

    def _calc_W_s1(self, k):
        μ = self.μ
        ρs = [lam / μ for lam in self.lambdas]

        sum_before = sum(ρs[i] for i in range(k - 1))
        sum_upto = sum(ρs[i] for i in range(k))

        denom = (1 - sum_before) * (1 - sum_upto)
        if denom <= 0:
            raise ValueError("Sistema instável para s = 1.")

        return (1 / μ) / denom

    def _calc_s2_P0(self, λ_total):
        μ = self.μ
        s = 2

        a = λ_total / μ
        ρ = λ_total / (s * μ)

        soma = 0
        soma += (a ** 0) / math.factorial(0)
        soma += (a ** 1) / math.factorial(1)

        soma += (a ** 2) / (2 * (1 - ρ))

        return 1 / soma

    def _calc_W_s2(self, k):
        """
        Implementação exata do slide para s = 2.
        """
        lambdas = [lam for lam in self.lambdas if lam > 0]
        λ_total = sum(lambdas)

        μ = self.μ
        s = 2
        ρ = λ_total / (s * μ)

        if ρ >= 1:
            raise ValueError("Sistema instável para s = 2.")

        P0 = self._calc_s2_P0(λ_total)

        λ1 = lambdas[0]

        Lq1 = (P0 * (λ_total / μ) ** 2 * ρ) / (2 * (1 - ρ) ** 2)

        L1 = Lq1 + (λ1 / μ)
        W1 = L1 / λ1

        if k == 1:
            return W1

        Ws = {1: W1}

        for i in range(2, k + 1):
            λi = lambdas[i - 1]
            λ_sum = sum(lambdas[:i])

            W_mix = 1 / (μ - λ_sum)

            num = sum(lambdas[j - 1] * Ws[j] for j in range(1, i))
            Ws[i] = (λ_sum * W_mix - num) / λi

        return Ws[k]


    def calc_W(self, k):
        lambdas = self.lambdas
        if k < 1 or k > 4 or lambdas[k - 1] <= 0:
            return 0.0

        if self.s == 1:
            return self._calc_W_s1(k)

        if self.s == 2:
            return self._calc_W_s2(k)


    def calc_Wq(self, k):
        W = self.calc_W(k)
        return W - (1 / self.μ) if W > 0 else 0.0

    def calc_L(self, k):
        λk = self.lambdas[k - 1]
        if λk <= 0:
            return 0.0
        return λk * self.calc_W(k)

    def calc_Lq(self, k):
        λk = self.lambdas[k - 1]
        if λk <= 0:
            return 0.0
        return λk * self.calc_Wq(k)
