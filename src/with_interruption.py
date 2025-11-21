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

    def calc_P0(self, k):
        """Probabilidade do sistema estar vazio (P₀)"""
        lambdas = [self.λ1, self.λ2, self.λ3, self.λ4]
        s = self.s
        λ = lambdas[k - 1]
        μ = self.μ
        ρ = λ / (s * μ)
        soma = sum((λ / μ) ** n / math.factorial(n) for n in range(s))
        soma += ((λ / μ) ** s / math.factorial(s)) * (1 / (1 - ρ))

        return 1 / soma

    def calc_W(self, k):
        """Tempo médio de espera no sistema para classe k"""
        s = self.s
        μ = self.μ
        λ = self.λ
        # L = self.calc_L(k)
        lambdas = [self.λ1, self.λ2, self.λ3, self.λ4]

        if s == 1:
            part0 = 1 / μ

            sum1 = 0
            for i in range(0, k):
                sum1 += lambdas[i - 1]
            part1 = 1 - (sum1 / (s * μ))

            sum2 = 0
            for i in range(0, k + 1):
                sum2 += lambdas[i - 1]
            part2 = 1 - (sum2 / (s * μ))

            return part0 / (part1 * part2)

        # if k == 1:
        #     return L / lambdas[0]
        # else:
        #     pass

    def calc_Wq(self, k):
        """Tempo médio de espera na fila para classe k"""
        μ = self.μ
        W = self.calc_W(k)

        return W - (1 / μ)

    def calc_L(self, k):
        """Número médio de clientes no sistema"""
        μ = self.μ
        # Lq = self.calc_Lq(k)
        W = self.calc_W(k)
        lambdas = [self.λ1, self.λ2, self.λ3, self.λ4]

        sum1 = 0
        for i in range(0, k):
            sum1 += lambdas[i]

        if self.s == 1:
            return W * sum1

        # if k == 1:
        #     return Lq + (sum(lambdas[0:k]) / μ)
        # else:
        #     return sum(lambdas[0:k]) * W

    def calc_Lq(self, k):
        """Número médio de clientes na fila"""
        lambdas = [self.λ1, self.λ2, self.λ3, self.λ4]
        λ = lambdas[k - 1]
        μ = self.μ
        s = self.s
        # ρ = λ / (s * μ)
        # P0 = self.calc_P0(k)
        sum1 = 0
        for i in range(0, k):
            sum1 += lambdas[i]

        if s == 1:
            return self.calc_L(k) - (sum1 / self.μ)

        # if k == 1:
        #     return (P0 * (λ / μ) ** s * ρ) / (math.factorial(s) * ((1 - ρ) ** 2))
        # else:
        #     return self.calc_L(k) - (sum1 / self.μ)
