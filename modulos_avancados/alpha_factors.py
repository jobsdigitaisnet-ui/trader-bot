import numpy as np
import requests
from loguru import logger

class AlphaFactorMining:
    """Mineração e combinação de fatores alpha para score composto (Ubiquant)"""
    
    def __init__(self):
        # Pesos otimizados baseados em pesquisa acadêmica de fatores crypto
        self.pesos = {
            'momentum': 0.30,
            'mean_reversion': 0.25,
            'volume_trend': 0.20,
            'skewness': 0.15,
            'volatility': 0.10
        }
    
    def calcular_fatores(self, candles):
        """Calcula 5 fatores alpha principais"""
        if len(candles) < 30:
            return 0, {}
        
        precos = np.array([c['close'] for c in candles])
        volumes = np.array([c['volume'] for c in candles])
        highs = np.array([c['high'] for c in candles])
        lows = np.array([c['low'] for c in candles])
        
        # 1. Momentum (14 períodos)
        mom = (precos[-1] - precos[-14]) / precos[-14] if len(precos) >= 14 else 0
        
        # 2. Mean Reversion (distância da média móvel de 20 períodos)
        media_20 = np.mean(precos[-20:]) if len(precos) >= 20 else precos[-1]
        mean_rev = (media_20 - precos[-1]) / media_20 if media_20 > 0 else 0
        
        # 3. Volume Trend (comparação volume recente vs anterior)
        vol_recente = np.mean(volumes[-10:]) if len(volumes) >= 10 else volumes[-1]
        vol_anterior = np.mean(volumes[-20:-10]) if len(volumes) >= 20 else vol_recente
        vol_trend = (vol_recente - vol_anterior) / vol_anterior if vol_anterior > 0 else 0
        
        # 4. Skewness (Assimetria dos retornos - indica viés de cauda)
        if len(precos) >= 20:
            retornos = np.diff(np.log(precos[-20:]))
            media_ret = np.mean(retornos)
            desvio_ret = np.std(retornos)
            skew = np.mean(((retornos - media_ret) / desvio_ret) ** 3) if desvio_ret > 0 else 0
        else:
            skew = 0
            
        # 5. Volatility (Inverse - menor volatilidade = score maior)
        if len(precos) >= 14:
            retornos = np.diff(np.log(precos[-14:]))
            vol = np.std(retornos)
            # Normaliza volatilidade (assumindo max teórico de 5% por período)
            vol_score = max(0, 1 - (vol / 0.05))
        else:
            vol_score = 0.5
        
        # Combina em Alpha Composite (-1 a +1)
        alpha = (mom * self.pesos['momentum'] + 
                 mean_rev * self.pesos['mean_reversion'] + 
                 vol_trend * self.pesos['volume_trend'] + 
                 skew * self.pesos['skewness'] +
                 vol_score * self.pesos['volatility'])
        
        # Normaliza para escala de -2 a +2 para somar ao Score Total
        alpha_normalizado = max(-2, min(2, alpha * 4))
        
        fatores = {
            'momentum': round(mom * 100, 2),
            'mean_reversion': round(mean_rev * 100, 2),
            'volume_trend': round(vol_trend * 100, 2),
            'skewness': round(skew, 2),
            'volatility_score': round(vol_score, 2)
        }
        
        return alpha_normalizado, fatores

    def analisar_ativo(self, symbol='BTC-USDT'):
        """Busca dados e calcula o alpha composite"""
        try:
            sym = symbol.replace("-", "")
            url = f'https://api.binance.com/api/v3/klines?symbol={sym}&interval=1h&limit=50'
            r = requests.get(url, timeout=5).json()
            
            candles = [{'close': float(c[4]), 'volume': float(c[5]), 'high': float(c[2]), 'low': float(c[3])} for c in r]
            alpha, fatores = self.calcular_fatores(candles)
            
            return alpha, fatores, candles[-1]['close']
            
        except Exception as e:
            logger.error(f"Erro no Alpha Factor Mining: {e}")
            return 0, {}, 0
