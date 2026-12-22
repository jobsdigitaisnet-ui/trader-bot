import numpy as np
import requests
from loguru import logger

class HybridStrategyEngine:
    """Combinação adaptativa de Momentum e Mean Reversion baseada em regime (Renaissance)"""
    
    def __init__(self):
        self.pesos_dinamicos = {
            'TENDENCIA': {'momentum': 0.75, 'mean_reversion': 0.25},
            'LATERAL': {'momentum': 0.25, 'mean_reversion': 0.75},
            'CRISE': {'momentum': 0.10, 'mean_reversion': 0.90} # Em crise, aposta-se quase só na reversão à média
        }
    
    def calcular_sinal_hibrido(self, candles, regime_atual='LATERAL'):
        """Calcula o sinal final ponderado pelo regime de mercado"""
        if len(candles) < 30:
            return 0.0, "Dados insuficientes"
        
        precos = np.array([c['close'] for c in candles])
        
        # 1. Score de Momentum (14 períodos)
        mom_14 = (precos[-1] - precos[-14]) / precos[-14]
        # Normaliza para escala -2 a +2 (assumindo max move de 5%)
        score_momentum = max(-2.0, min(2.0, mom_14 * 40))
        
        # 2. Score de Mean Reversion (Bollinger Bands simplificado)
        media_20 = np.mean(precos[-20:])
        desvio_20 = np.std(precos[-20:])
        if desvio_20 > 0:
            zscore_preco = (precos[-1] - media_20) / desvio_20
            # Se preço está muito abaixo da média, score de reversão é positivo (compra)
            score_mean_rev = -zscore_preco 
            score_mean_rev = max(-2.0, min(2.0, score_mean_rev))
        else:
            score_mean_rev = 0.0
        
        # 3. Aplica pesos dinâmicos baseados no regime (do Módulo HMM)
        pesos = self.pesos_dinamicos.get(regime_atual, self.pesos_dinamicos['LATERAL'])
        
        score_final = (score_momentum * pesos['momentum']) + (score_mean_rev * pesos['mean_reversion'])
        
        # Normaliza o score final para -2.0 a +2.0
        score_final = max(-2.0, min(2.0, score_final))
        
        motivo = f"Regime: {regime_atual} | Mom: {score_momentum:+.2f} | MR: {score_mean_rev:+.2f}"
        
        return score_final, motivo

    def analisar_ativo(self, symbol='BTC-USDT', regime_atual='LATERAL'):
        """Busca dados e calcula o sinal híbrido"""
        try:
            sym = symbol.replace("-", "")
            url = f'https://api.binance.com/api/v3/klines?symbol={sym}&interval=1h&limit=50'
            r = requests.get(url, timeout=5).json()
            
            candles = [{'close': float(c[4])} for c in r]
            score, motivo = self.calcular_sinal_hibrido(candles, regime_atual)
            
            return score, motivo, candles[-1]['close']
            
        except Exception as e:
            logger.error(f"Erro no Hybrid Strategy: {e}")
            return 0.0, "Erro na busca de dados", 0
