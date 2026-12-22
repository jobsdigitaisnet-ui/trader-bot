import numpy as np
import requests
from loguru import logger

class VolatilitySizing:
    """Ajusta tamanho da posição baseado na volatilidade atual"""
    
    def __init__(self, lookback=20):
        self.lookback = lookback
    
    def calcular_multiplicador(self, symbol='BTC-USDT'):
        try:
            sym = symbol.replace("-", "")
            url = f'https://api.binance.com/api/v3/klines?symbol={sym}&interval=1h&limit={self.lookback + 10}'
            r = requests.get(url, timeout=5).json()
            
            precos = [float(c[4]) for c in r]
            retornos = np.diff(np.log(precos))
            
            vol_atual = np.std(retornos[-self.lookback:])
            vol_media = np.std(retornos)
            
            if vol_media == 0:
                return 1.0, "NEUTRO"
            
            ratio = vol_atual / vol_media
            
            # Ajusta tamanho baseado na volatilidade
            if ratio > 2.0:  # Volatilidade 2x acima da média
                multiplicador = 0.5
                classificacao = "VOL_ALTA"
            elif ratio < 0.5:  # Volatilidade muito baixa
                multiplicador = 1.2
                classificacao = "VOL_BAIXA"
            else:
                multiplicador = 1.0
                classificacao = "VOL_NORMAL"
            
            motivo = f"Vol atual: {vol_atual:.4f} | Vol média: {vol_media:.4f} | Ratio: {ratio:.2f}x"
            
            return multiplicador, classificacao, motivo
            
        except Exception as e:
            logger.error(f"Erro no Volatility Sizing: {e}")
            return 1.0, "ERRO", str(e)
