import ccxt
import numpy as np
from loguru import logger

class GestaoRiscoDinamico:
    def __init__(self, exchange, risk_per_trade=0.01, max_drawdown=0.10):
        self.exchange = exchange
        self.risk_per_trade = risk_per_trade
        self.max_drawdown = max_drawdown
        self.capital_inicial = 5000
        self.capital_atual = 5000

    def calcular_atr(self, symbol, timeframe='1h', period=14):
        try:
            ohlcv = self.exchange.fetch_ohlcv(symbol, timeframe, limit=period+1)
            highs = np.array([candle[2] for candle in ohlcv])
            lows = np.array([candle[3] for candle in ohlcv])
            closes = np.array([candle[4] for candle in ohlcv[:-1]])
            tr1 = highs[1:] - lows[1:]
            tr2 = np.abs(highs[1:] - closes)
            tr3 = np.abs(lows[1:] - closes)
            tr = np.maximum(np.maximum(tr1, tr2), tr3)
            return float(np.mean(tr))
        except Exception as e:
            logger.error(f"Erro ATR: {e}")
            return None

    def calcular_tamanho_posicao(self, symbol, preco_entrada, stop_loss):
        drawdown = (self.capital_inicial - self.capital_atual) / self.capital_inicial
        fator_drawdown = max(0.5, 1 - (drawdown / self.max_drawdown))
        risco_dolar = self.capital_atual * self.risk_per_trade * fator_drawdown
        distancia_stop = abs(preco_entrada - stop_loss)
        if distancia_stop == 0:
            return 0
        tamanho = risco_dolar / distancia_stop
        atr = self.calcular_atr(symbol)
        if atr and distancia_stop < atr * 0.5:
            logger.warning(f"Stop apertado: {distancia_stop:.2f} < ATR*0.5={atr*0.5:.2f}")
            tamanho *= 0.5
        return tamanho

    def atualizar_capital(self, saldo_atual):
        self.capital_atual = saldo_atual

    def deve_operar(self):
        drawdown = (self.capital_inicial - self.capital_atual) / self.capital_inicial
        if drawdown >= self.max_drawdown:
            logger.warning(f"Drawdown max: {drawdown*100:.1f}%")
            return False
        return True
