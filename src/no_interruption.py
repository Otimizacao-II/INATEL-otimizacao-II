import math


class NoInterruption:
    def __init__(self, λ, μ, s, k, λ1=0, λ2=0, λ3=0, λ4=0):
        self.λ = λ
        self.μ = μ
        self.s = s
        self.k = k
        self.λ1 = λ1
        self.λ2 = λ2
        self.λ3 = λ3
        self.λ4 = λ4

    def calc_W(self, k):
        """Tempo médio de espera no sistema para classe k"""
        s = self.s
        μ = self.μ
        λ = self.λ

        lambdas = [self.λ1, self.λ2, self.λ3, self.λ4]
        r = λ / μ

        sum1 = 0
        for j in range(0, s):
            sum1 += (r**j) / math.factorial(j)

        part1 = (math.factorial(s) * (((s * μ) - λ) / (r**s)) * sum1) + (s * μ)
        print((((s * μ) - λ) / (r**s)))

        sum2 = 0
        for i in range(0, k):
            sum2 += lambdas[i - 1]
        part2 = 1 - (sum2 / (s * μ))

        sum3 = 0
        for i in range(0, k + 1):
            sum3 += lambdas[i - 1]
        part3 = 1 - (sum3 / (s * μ))

        return (1 / (part1 * part2 * part3)) + 1 / μ

    def calc_Wq(self, k):
        """Tempo médio de espera na fila para classe k"""
        return self.calc_W(k) - 1 / self.μ

    def calc_L(self, k):
        """Número médio de clientes no sistema"""
        lambdas = [self.λ1, self.λ2, self.λ3, self.λ4]
        λk = lambdas[k - 1]
        return λk * self.calc_W(k)

    def calc_Lq(self, k):
        """Número médio de clientes na fila"""
        lambdas = [self.λ1, self.λ2, self.λ3, self.λ4]
        λk = lambdas[k - 1]
        return λk * self.calc_Wq(k)
