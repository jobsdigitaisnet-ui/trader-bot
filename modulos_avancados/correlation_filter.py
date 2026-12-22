import numpy as np
import requests
from loguru import logger

class CorrelationFilter:
    """Filtra operações quando ativos estão muito correlacionados"""
    
    def __init__(self, lookback=24):
        self.lookback = lookback
    
    def calcular_correlacao(self, symbol1='BTC-USDT', symbol2='ETH-USDT'):
        try:
            # Busca dados do primeiro ativo
            sym1 = symbol1.replace("-", "")
            url1 = f'https://api.binance.com/api/v3/klines?symbol={sym1}&interval=1h&limit={self.lookback}'
            r1 = requests.get(url1, timeout=5).json()
            precos1 = [float(c[4]) for c in r1]
            
            # Busca dados do segundo ativo
            sym2 = symbol2.replace("-", "")
            url2 = f'https://api.binance.com/api/v3/klines?symbol={sym2}&interval=1h&limit={self.lookback}'
            r2 = requests.get(url2, timeout=5).json()
            precos2 = [float(c[4]) for c in r2]
            
            # Calcula correlação
            correlacao = np.corrcoef(precos1, precos2)[0, 1]
            
            # Classifica
            if correlacao > 0.95:
                classificacao = "ALTA_CORRELACAO"
                multiplicador = 0.5  # Reduz tamanho pela metade
            elif correlacao < 0.70:
                classificacao = "BAIXA_CORRELACAO"
                multiplicador = 1.0  # Mantém tamanho normal
            else:
                classificacao = "CORRELACAO_NORMAL"
                multiplicador = 1.0
            
            motivo = f"Correlação {symbol1} vs {symbol2}: {correlacao:.2f}"
            
            return correlacao, multiplicador, classificacao, motivo
            
        except Exception as e:
            logger.error(f"Erro na Correlação: {e}")
            return 0.0, 1.0, "ERRO", str(e)
