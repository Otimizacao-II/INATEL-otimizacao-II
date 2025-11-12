import math


class MMSK:
    def __init__(self, λ, μ, s, k):
        self.λ = λ
        self.μ = μ
        self.s = s
        self.k = k
        self.ρ = λ / (s * μ)
        self.P0 = self._calc_P0()

    def calc_P0(self):
        """Probabilidade de haver 0 clientes no sistema"""
        λ = self.λ
        μ = self.μ
        s = self.s
        k = self.k
        ρ = self.ρ

        sum1 = 0
        for i in range(0, s):
            sum1 += (((λ / μ) ** i) / math.factorial(i)) + (
                ((λ / μ) ** s) / math.factorial(s)
            )

        sum2 = 0
        for i in range(s + 1, k):
            sum2 += ρ ** (i - s)

        return 1 / (sum1 * sum2)

    def calc_P(self, n):
        """Probabilidade de haver n clientes no sistema"""
        λ = self.λ
        μ = self.μ
        s = self.s
        k = self.k
        ρ = self.ρ
        P0 = self.P0

        if n < s:
            return (((λ / μ) ** n) / math.factorial(n)) * P0
          
        elif n >= s and n <= k:
          return (((λ / μ) ** n) / (math.factorial(s) * (s ** (n - s)))) * P0
        
        else:
          return 0
    
    def calc_Lq(self):
        """Número médio de clientes na fila"""
        λ = self.λ
        μ = self.μ
        s = self.s
        k = self.k
        ρ = self.ρ
        P0 = self.P0

        part1 = (P0 * ((λ / μ) ** s) * ρ) / (math.factorial(s) * ((1 - ρ) ** 2))
        
        part2 = (1 - (ρ ** (k - s)) - ((k - s) * (ρ ** (k - s)) * (1 - ρ)))
        
        return part1 * part2
      
    