from loguru import logger

class KellyCriterion:
    def __init__(self, capital, max_kelly_fraction=0.25):
        self.capital = capital
        self.max_kelly_fraction = max_kelly_fraction
        self.vitorias = 0
        self.derrotas = 0
        self.ganho_medio = 0
        self.perda_media = 0
    
    def registrar_resultado(self, lucro):
        if lucro > 0:
            self.vitorias += 1
            self.ganho_medio = (self.ganho_medio * (self.vitorias - 1) + lucro) / self.vitorias
        else:
            self.derrotas += 1
            self.perda_media = (self.perda_media * (self.derrotas - 1) + abs(lucro)) / self.derrotas
    
    def calcular(self):
        total = self.vitorias + self.derrotas
        if total < 10:
            return 0.01
        win_rate = self.vitorias / total
        if self.perda_media == 0:
            return 0.01
        payoff_ratio = self.ganho_medio / self.perda_media
        kelly = (payoff_ratio * win_rate - (1 - win_rate)) / payoff_ratio
        kelly = max(0, min(kelly, self.max_kelly_fraction))
        return kelly
    
    def tamanho_posicao(self, preco, stop_loss):
        kelly_frac = self.calcular()
        risco_dolar = self.capital * kelly_frac
        distancia_stop = abs(preco - stop_loss)
        if distancia_stop == 0:
            return 0
        return risco_dolar / distancia_stop
