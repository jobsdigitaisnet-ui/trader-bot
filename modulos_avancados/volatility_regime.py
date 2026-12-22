import numpy as np
from loguru import logger

class VolatilityRegime:
    def __init__(self):
        self.historico_atr = []
        self.regime_atual = "NORMAL"
    
    def classificar(self, atr_atual):
        self.historico_atr.append(atr_atual)
        if len(self.historico_atr) > 100:
            self.historico_atr = self.historico_atr[-100:]
        if len(self.historico_atr) < 20:
            return "NORMAL", "Dados insuficientes"
        atr_medio = np.mean(self.historico_atr[-20:])
        atr_desvio = np.std(self.historico_atr[-20:])
        if atr_desvio == 0:
            return "NORMAL", "Volatilidade constante"
        zscore = (atr_atual - atr_medio) / atr_desvio
        if zscore > 2:
            self.regime_atual = "EXTREMA"
            return "EXTREMA", f"ATR {atr_atual:.2f} muito acima da média {atr_medio:.2f}"
        elif zscore > 1:
            self.regime_atual = "ALTA"
            return "ALTA", f"ATR {atr_atual:.2f} acima da média {atr_medio:.2f}"
        elif zscore < -1:
            self.regime_atual = "BAIXA"
            return "BAIXA", f"ATR {atr_atual:.2f} abaixo da média {atr_medio:.2f}"
        else:
            self.regime_atual = "NORMAL"
            return "NORMAL", f"ATR {atr_atual:.2f} dentro da normalidade"
