import math


class WithInterruption:
    def __init__(self, λ, μ, s, k, λ1=0, λ2=0, λ3=0, λ4=0):
        self.λ = λ
        self.μ = μ
        self.s = s
        self.k = k
        self.ρ = λ / (s * μ)
        self.λ1 = λ1
        self.λ2 = λ2
        self.λ3 = λ3
        self.λ4 = λ4

    def calc_P0(self, k):
        """Probabilidade do sistema estar vazio (P₀)"""
        s = self.s
        
        if s == 1:
            lambdas = [self.λ1, self.λ2, self.λ3, self.λ4]
            λ = lambdas[k - 1]
            μ = self.μ
            ρ = λ / (s * μ)
            soma = sum((λ / μ) ** n / math.factorial(n) for n in range(s))
            soma += ((λ / μ) ** s / math.factorial(s)) * (1 / (1 - ρ))

            return 1 / soma
        else:
            λ, μ, ρ = self.λ, self.μ, self.ρ
            soma = sum((λ / μ) ** n / math.factorial(n) for n in range(s))
            soma += ((λ / μ) ** s / math.factorial(s)) * (1 / (1 - ρ))
            return 1 / soma

    def calc_W(self, k):
        """Tempo médio de espera no sistema para classe k"""

        if self.s == 1:
            s = self.s
            μ = self.μ
            λ = self.λ
            lambdas = [self.λ1, self.λ2, self.λ3, self.λ4]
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
        else:
            s = self.s
            μ = self.μ
            lambdas = [self.λ1, self.λ2, self.λ3, self.λ4]
            λ_total_ate_k = sum(lambdas[:k])
            λ_total_ate_k_minus_1 = sum(lambdas[: k - 1])
            ρ1 = λ_total_ate_k_minus_1 / (s * μ)
            ρ2 = λ_total_ate_k / (s * μ)
            Wk = (1 / μ) / ((1 - ρ1) * (1 - ρ2))
            return Wk



    def calc_Wq(self, k):
        """Tempo médio de espera na fila para classe k"""
        μ = self.μ
        W = self.calc_W(k)
        return W - (1 / μ)


    def calc_L(self, k):
        """Número médio de clientes no sistema"""

        if self.s == 1:
            μ = self.μ
            W = self.calc_W(k)
            lambdas = [self.λ1, self.λ2, self.λ3, self.λ4]

            sum1 = 0
            for i in range(0, k):
                sum1 += lambdas[i]
            return W * sum1
        else:
            if k == 1:
                lambdas = [self.λ1, self.λ2, self.λ3, self.λ4]
                λ = lambdas[k - 1]
                μ = self.μ
                Lq = self.calc_Lq(k)
                return Lq + (λ / μ)
            elif k > 1:
                λ = self.λ
                W = self.calc_W(k)
                return λ * W
            

    def calc_Lq(self, k):
        """Número médio de clientes na fila"""

        if self.s == 1:
            lambdas = [self.λ1, self.λ2, self.λ3, self.λ4]
            λ = lambdas[k - 1]
            μ = self.μ
            sum1 = 0
            for i in range(0, k):
                sum1 += lambdas[i]
            s = self.s
            return self.calc_L(k) - (sum1 / self.μ)
        else:
            if k == 1:
                P0 = self.calc_P0(k)
                λ = self.λ
                μ = self.μ
                s = self.s
                ρ = λ / (s * μ)
                op1 = P0 * ((λ / μ) ** s) * ρ
                op2 = math.factorial(s) * ((1 - ρ) ** 2)
                return op1 / op2 + (λ / μ)
            elif k > 1:
                λ = self.λ
                μ = self.μ
                L = self.calc_L(k)
                return L - (λ / μ)
