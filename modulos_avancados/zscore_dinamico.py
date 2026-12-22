import numpy as np
from loguru import logger

class ZScoreDinamico:
    def __init__(self, period=20, entry_threshold=2.0, exit_threshold=0.5):
        self.period = period
        self.entry_threshold = entry_threshold
        self.exit_threshold = exit_threshold
        self.historico_precos = []
    
    def calcular(self, preco_atual):
        self.historico_precos.append(preco_atual)
        if len(self.historico_precos) < self.period:
            return 0, "INSUFICIENTE"
        if len(self.historico_precos) > self.period * 3:
            self.historico_precos = self.historico_precos[-self.period*2:]
        dados = np.array(self.historico_precos[-self.period:])
        media = np.mean(dados)
        desvio = np.std(dados)
        if desvio == 0:
            return 0, "NEUTRO"
        zscore = (preco_atual - media) / desvio
        if zscore < -self.entry_threshold:
            return zscore, "MUITO_BARATO"
        elif zscore > self.entry_threshold:
            return zscore, "MUITO_CARO"
        elif abs(zscore) < self.exit_threshold:
            return zscore, "NEUTRO"
        elif zscore < 0:
            return zscore, "BARATO"
        else:
            return zscore, "CARO"
