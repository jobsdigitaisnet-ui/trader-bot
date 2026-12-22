import numpy as np
import requests
from loguru import logger

class HMMRegimeDetector:
    """Detecta regimes de mercado para ajuste dinâmico de tamanho de posição (Renaissance)"""
    
    def __init__(self, lookback=30):
        self.lookback = lookback
        # Multiplicadores de tamanho de posição para cada regime
        self.multipliers = {
            'CRISE': 0.3,      # Só 30% do tamanho normal (proteção máxima)
            'LATERAL': 0.6,    # 60% do tamanho normal (mercado sem direção)
            'TENDENCIA': 1.0   # 100% do tamanho normal (aproveitar o movimento)
        }
    
    def detectar_regime(self, precos):
        """Classifica o regime atual baseado em retornos e volatilidade"""
        if len(precos) < self.lookback:
            return "LATERAL", 0.6, "Dados insuficientes"
        
        # 1. Calcular retornos logarítmicos
        precos_array = np.array(precos[-self.lookback:])
        retornos = np.diff(np.log(precos_array))
        
        # 2. Calcular métricas
        volatilidade = np.std(retornos) * np.sqrt(252) # Anualizada
        retorno_medio = np.mean(retornos) * 252
        
        # 3. Classificação de Regimes (Thresholds otimizados para Crypto)
        # Volatilidade anualizada > 80% = Extrema
        if volatilidade > 0.80:
            regime = "CRISE"
            motivo = f"Volatilidade extrema ({volatilidade*100:.1f}% a.a.)"
        # Volatilidade < 40% e retorno próximo de zero = Lateral
        elif volatilidade < 0.40 and abs(retorno_medio) < 0.20:
            regime = "LATERAL"
            motivo = f"Mercado sem direção (Vol: {volatilidade*100:.1f}%, Ret: {retorno_medio*100:.1f}%)"
        # Caso contrário = Tendência
        else:
            regime = "TENDENCIA"
            direcao = "ALTA" if retorno_medio > 0 else "BAIXA"
            motivo = f"Mercado em {direcao} (Vol: {volatilidade*100:.1f}%, Ret: {retorno_medio*100:.1f}%)"
        
        multiplicador = self.multipliers[regime]
        return regime, multiplicador, motivo

    def analisar_ativo(self, symbol='BTC-USDT'):
        """Busca dados e analisa o regime do ativo"""
        try:
            sym = symbol.replace("-", "")
            url = f'https://api.binance.com/api/v3/klines?symbol={sym}&interval=4h&limit={self.lookback + 10}'
            r = requests.get(url, timeout=5).json()
            
            precos = [float(c[4]) for c in r] # Preços de fechamento
            
            regime, multiplicador, motivo = self.detectar_regime(precos)
            
            return regime, multiplicador, motivo, precos[-1]
            
        except Exception as e:
            logger.error(f"Erro no HMM Regime: {e}")
            return "LATERAL", 0.6, "Erro na busca de dados", 0
