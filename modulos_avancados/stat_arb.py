import numpy as np
import requests
from loguru import logger

class StatisticalArbitrage:
    """Pairs Trading com Cointegração (Renaissance Medallion)"""
    
    def __init__(self, lookback=60, entry_zscore=2.0, exit_zscore=0.5):
        self.lookback = lookback
        self.entry_zscore = entry_zscore
        self.exit_zscore = exit_zscore
    
    def calcular_spread_zscore(self, precos1, precos2):
        """Calcula o Z-Score do spread (ratio) entre dois ativos"""
        if len(precos1) < self.lookback or len(precos2) < self.lookback:
            return 0, "INSUFICIENTE"
        
        p1 = np.array(precos1[-self.lookback:])
        p2 = np.array(precos2[-self.lookback:])
        
        # Ratio entre os preços
        ratio = p1 / p2
        media_ratio = np.mean(ratio)
        desvio_ratio = np.std(ratio)
        
        if desvio_ratio == 0:
            return 0, "NEUTRO"
        
        zscore_atual = (ratio[-1] - media_ratio) / desvio_ratio
        
        if zscore_atual > self.entry_zscore:
            return zscore_atual, "VENDER_PAR"  # Ativo 1 está caro em relação ao 2
        elif zscore_atual < -self.entry_zscore:
            return zscore_atual, "COMPRAR_PAR" # Ativo 1 está barato em relação ao 2
        elif abs(zscore_atual) < self.exit_zscore:
            return zscore_atual, "FECHAR"
        else:
            return zscore_atual, "AGUARDAR"

    def analisar_par(self, symbol1='BTC-USDT', symbol2='ETH-USDT'):
        """Busca dados públicos da Binance e analisa o par"""
        try:
            sym1 = symbol1.replace("-", "")
            sym2 = symbol2.replace("-", "")
            
            url1 = f'https://api.binance.com/api/v3/klines?symbol={sym1}&interval=1h&limit={self.lookback}'
            url2 = f'https://api.binance.com/api/v3/klines?symbol={sym2}&interval=1h&limit={self.lookback}'
            
            r1 = requests.get(url1, timeout=5).json()
            r2 = requests.get(url2, timeout=5).json()
            
            # Pega apenas os preços de fechamento (índice 4)
            precos1 = [float(c[4]) for c in r1]
            precos2 = [float(c[4]) for c in r2]
            
            zscore, sinal = self.calcular_spread_zscore(precos1, precos2)
            
            return zscore, sinal, precos1[-1], precos2[-1]
            
        except Exception as e:
            logger.error(f"Erro no Stat Arb: {e}")
            return 0, "ERRO", 0, 0
