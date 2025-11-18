import math

class MMSN:
    def __init__(self, λ, μ, s, N):
        self.λ = λ
        self.μ = μ
        self.s = s
        self.N = N
        self.P0 = self.calc_P0()

    def calc_P0(self):
      """Probabilidade de haver 0 cliente no sistema"""
      λ, μ, s, N = self.λ, self.μ, self.s, self.N
      r = λ / μ

      sum1 = 0.0
      for n in range(0, s):
          sum1 += (math.factorial(N) / math.factorial(N - n)) * ((r ** n) / math.factorial(n))

      sum2 = 0.0
      for n in range(s, N + 1):
          sum2 += (math.factorial(N) / math.factorial(N - n)) * (
              (r ** n) / (math.factorial(s) * (s ** (n - s)))
          )

      return 1.0 / (sum1 + sum2)

    def calc_P(self, n):
      """Probabilidade de haver n clientes no sistema"""
      λ, μ, s, N, P0 = self.λ, self.μ, self.s, self.N, self.P0
      r = λ / μ

      if n < 0 or n > N:
          return 0

      if n < s:
          return P0 * (math.factorial(N) / math.factorial(N - n)) * ((r ** n) / math.factorial(n))

      return P0 * (math.factorial(N) / math.factorial(N - n)) * (
          (r ** n) / (math.factorial(s) * (s ** (n - s)))
      )

    def calc_L(self):
      """Número médio de clientes no sistema"""
      return sum(n * self.calc_P(n) for n in range(0, self.N + 1))

    def calc_Lq(self):
      """Número médio de clientes na fila"""
      s = self.s
      L = self.calc_L()

      busy_servers = sum(n * self.calc_P(n) for n in range(1, s))
      full_service = s * sum(self.calc_P(n) for n in range(s, self.N + 1))

      return L - (busy_servers + full_service)

    def lambda_effective(self):
        return self.λ * (self.N - self.calc_L())

    def calc_W(self):
      """Tempo médio gasto no sistema"""
      λ_eff = self.lambda_effective()
      L = self.calc_L()
      return L / λ_eff if λ_eff > 0 else float("inf")

    def calc_Wq(self):
      """Tempo médio de espera na fila"""
      λ_eff = self.lambda_effective()
      Lq = self.calc_Lq()
      return Lq / λ_eff if λ_eff > 0 else float("inf")