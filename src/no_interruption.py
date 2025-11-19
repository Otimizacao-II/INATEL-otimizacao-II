import math

class NoInterruption:
  def __init__(self, λ, μ, s, k):
    self.λ = λ
    self.μ = μ
    self.s = s
    self.k = k
  
  def calc_W(self):
    """Tempo médio de espera no sistema"""
    λ, μ, s, k = self.λ, self.μ, self.s, self.k
    r = λ / μ
    
    sum1 = 0
    for i in range(0, s - 1):
      r ** i / 