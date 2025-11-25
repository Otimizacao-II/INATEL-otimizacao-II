import math


class MMS:
    def __init__(self, λ, μ, s):
        self.λ = λ
        self.μ = μ
        self.s = s
        self.ρ = λ / (s * μ)
        self.P0 = self._calc_P0()

    def _calc_P0(self):
        """Probabilidade do sistema estar vazio (P₀)"""
        s, λ, μ, ρ = self.s, self.λ, self.μ, self.ρ
        soma = sum((λ / μ) ** n / math.factorial(n) for n in range(s))
        soma += ((λ / μ) ** s / math.factorial(s)) * (1 / (1 - ρ))
        return 1 / soma

    def P(self, n):
        """Probabilidade de haver n clientes no sistema"""
        s, λ, μ, P0 = self.s, self.λ, self.μ, self.P0
        if n < s:
            return P0 * ((λ / μ) ** n) / math.factorial(n)
        return P0 * ((λ / μ) ** n) / (math.factorial(s) * (s ** (n - s)))

    def Lq(self):
        """Número médio de clientes na fila (Lq)"""
        s, λ, μ, ρ, P0 = self.s, self.λ, self.μ, self.ρ, self.P0
        return (P0 * ((λ / μ) ** s) * ρ) / (math.factorial(s) * ((1 - ρ) ** 2))

    def Wq(self):
        """Tempo médio de espera na fila por cliente (Wq)"""
        return self.Lq() / self.λ

    def L(self):
        """Número médio de clientes no sistema (L)"""
        return self.Lq() + (self.λ / self.μ)

    def W(self):
        """Tempo médio gasto no sistema por cliente (W)"""
        return self.L() / self.λ

    def P_N_gt_n(self, n):
        """Probabilidade de haver mais que n clientes no sistema"""
        sum = 0
        for i in range(0, n + 1):
            sum += self.P(i)

        return 1 - sum

    def P_W_gt_t(self, t):
        """Probabilidade do tempo de espera no sistema (W) > t"""
        s, μ, ρ, λ, P0 = self.s, self.μ, self.ρ, self.λ, self.P0
        op1 = P0 * ((λ / μ) ** s) / (math.factorial(s) * (1 - ρ))
        op2 = (1 - math.exp(-μ * t * (s - 1 - (λ / μ)))) / (s - 1 - (λ / μ))

        op3 = 1 + op1 * op2
        return math.exp(-μ * t) * op3

    def P_Wq_gt_t(self, t):
        """Probabilidade de o tempo de espera na fila (Wq) > t"""
        s, μ, ρ, λ, P0 = self.s, self.μ, self.ρ, self.λ, self.P0
        P_espera = ((λ / μ) ** s * P0) / (math.factorial(s) * (1 - ρ))
        return P_espera * math.exp(-s * μ * (1 - ρ) * t)
