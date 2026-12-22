import numpy as np
from loguru import logger

class RSIDivergence:
    def __init__(self, rsi_period=14, lookback=30):
        self.rsi_period = rsi_period
        self.lookback = lookback
    
    def detectar(self, candles_with_rsi):
        if len(candles_with_rsi) < self.lookback:
            return None
        dados = candles_with_rsi[-self.lookback:]
        fundos = []
        for i in range(2, len(dados) - 2):
            if (dados[i]['low'] <= dados[i-1]['low'] and dados[i]['low'] <= dados[i-2]['low'] and
                dados[i]['low'] <= dados[i+1]['low'] and dados[i]['low'] <= dados[i+2]['low']):
                fundos.append({'idx': i, 'preco': dados[i]['low'], 'rsi': dados[i]['rsi']})
        topos = []
        for i in range(2, len(dados) - 2):
            if (dados[i]['high'] >= dados[i-1]['high'] and dados[i]['high'] >= dados[i-2]['high'] and
                dados[i]['high'] >= dados[i+1]['high'] and dados[i]['high'] >= dados[i+2]['high']):
                topos.append({'idx': i, 'preco': dados[i]['high'], 'rsi': dados[i]['rsi']})
        if len(fundos) >= 2:
            f1, f2 = fundos[-2], fundos[-1]
            if f2['preco'] < f1['preco'] and f2['rsi'] > f1['rsi']:
                logger.info(f"BULLISH DIVERGENCE: Preço {f2['preco']:.2f} < {f1['preco']:.2f}, RSI {f2['rsi']:.1f} > {f1['rsi']:.1f}")
                return "BULLISH"
        if len(topos) >= 2:
            t1, t2 = topos[-2], topos[-1]
            if t2['preco'] > t1['preco'] and t2['rsi'] < t1['rsi']:
                logger.info(f"BEARISH DIVERGENCE: Preço {t2['preco']:.2f} > {t1['preco']:.2f}, RSI {t2['rsi']:.1f} < {t1['rsi']:.1f}")
                return "BEARISH"
        return None
