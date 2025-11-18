import math


class MMSK:
    def __init__(self, λ, μ, s, k):
        self.λ = λ
        self.μ = μ
        self.s = s
        self.k = k
        self.ρ = λ / (s * μ)
        self.P0 = self.calc_P0()

    # def calc_P0(self):
    #     """Probabilidade de haver 0 clientes no sistema"""
    #     λ, μ, s, k, ρ = self.λ, self.μ, self.s, self.k, self.ρ

    #     sum1 = 0
    #     for n in range(0, s):
    #         sum1 += (((λ / μ) ** n) / math.factorial(n)) + (((λ / μ) ** s) / math.factorial(s))

    #     sum2 = 0
    #     for n in range(s + 1, k):
    #         sum2 += ρ ** (n - s)

    #     return 1 / (sum1 * sum2)

    def calc_P0(self):
        lam, mu, s, k = self.λ, self.μ, self.s, self.k
        r = lam / mu
        rho = self.ρ
        sum1 = sum((r**n) / math.factorial(n) for n in range(0, s))
        if abs(1 - rho) > 1e-12:
            sum2 = (r**s) / math.factorial(s) * (1 - rho ** (k - s + 1)) / (1 - rho)
        else:
            # rho ~ 1: use limit
            sum2 = (r**s) / math.factorial(s) * (k - s + 1)
        return 1.0 / (sum1 + sum2)

    def calc_P(self, n):
        lam, mu, s, k = self.λ, self.μ, self.s, self.k
        P0 = self.P0
        if n < 0 or n > k:
            return 0.0
        if n < s:
            return ((lam / mu) ** n / math.factorial(n)) * P0
        else:
            return ((lam / mu) ** n / (math.factorial(s) * (s ** (n - s)))) * P0

    def calc_Lq(self):
        """Número médio de clientes na fila"""
        λ = self.λ
        μ = self.μ
        s = self.s
        k = self.k
        ρ = self.ρ
        P0 = self.P0

        part1 = (P0 * ((λ / μ) ** s) * ρ) / (math.factorial(s) * ((1 - ρ) ** 2))

        part2 = 1 - (ρ ** (k - s)) - ((k - s) * (ρ ** (k - s)) * (1 - ρ))

        return part1 * part2

    def lambda_effective(self):
        return self.λ * (1 - self.calc_P(self.k))

    def calc_Wq(self):
        Lq = self.calc_Lq()
        lam_eff = self.lambda_effective()
        return Lq / lam_eff if lam_eff > 0 else float("inf")

    def calc_L(self):
        return sum(n * self.calc_P(n) for n in range(0, self.k + 1))

    def calc_W(self):
        L = self.calc_L()
        lam_eff = self.lambda_effective()
        return L / lam_eff if lam_eff > 0 else float("inf")
