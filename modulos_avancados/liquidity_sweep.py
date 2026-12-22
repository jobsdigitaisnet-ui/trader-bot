import numpy as np
import requests
from loguru import logger

class LiquiditySweepDetector:
    """Detecta caça de stops (Liquidity Sweeps) institucionais"""
    
    def __init__(self, lookback=20):
        self.lookback = lookback
    
    def detectar_sweep(self, candles):
        """
        Detecta se o preço rompeu um topo/fundo recente mas fechou no lado oposto.
        Isso indica absorção institucional de ordens de stop.
        """
        if len(candles) < self.lookback + 2:
            return "NEUTRO", 0, "Dados insuficientes"
        
        highs = np.array([c['high'] for c in candles])
        lows = np.array([c['low'] for c in candles])
        closes = np.array([c['close'] for c in candles])
        opens = np.array([c['open'] for c in candles])
        
        # Identifica topos e fundos dos últimos 'lookback' candles (excluindo o atual)
        topos_recentes = highs[-(self.lookback+1):-1]
        fundos_recentes = lows[-(self.lookback+1):-1]
        
        topo_referencia = np.max(topos_recentes)
        fundo_referencia = np.min(fundos_recentes)
        
        candle_atual_high = highs[-1]
        candle_atual_low = lows[-1]
        candle_atual_close = closes[-1]
        candle_atual_open = opens[-1]
        
        # 1. Bullish Sweep (Caça de stops de venda abaixo do fundo, mas fecha acima)
        # Condição: Mínimo atual rompeu o fundo de referência, mas o fechamento está ACIMA do fundo
        if candle_atual_low < fundo_referencia and candle_atual_close > fundo_referencia:
            # Confirmação extra: o corpo do candle é de alta (close > open) ou deixou pavio inferior longo
            pavio_inferior = candle_atual_close - candle_atual_low
            corpo = abs(candle_atual_close - candle_atual_open)
            if pavio_inferior > corpo * 1.5: # Pavio pelo menos 1.5x maior que o corpo
                return "BULLISH_SWEEP", 2.0, f"Rompeu fundo ({fundo_referencia:.2f}) e reverteu com força"
        
        # 2. Bearish Sweep (Caça de stops de compra acima do topo, mas fecha abaixo)
        # Condição: Máximo atual rompeu o topo de referência, mas o fechamento está ABAIXO do topo
        if candle_atual_high > topo_referencia and candle_atual_close < topo_referencia:
            # Confirmação extra: pavio superior longo
            pavio_superior = candle_atual_high - candle_atual_close
            corpo = abs(candle_atual_close - candle_atual_open)
            if pavio_superior > corpo * 1.5:
                return "BEARISH_SWEEP", -2.0, f"Rompeu topo ({topo_referencia:.2f}) e reverteu com força"
        
        return "NEUTRO", 0.0, "Nenhum sweep detectado"

    def analisar_ativo(self, symbol='BTC-USDT'):
        """Busca dados de 15min para detectar sweeps de curto prazo"""
        try:
            sym = symbol.replace("-", "")
            # Usa 15min para maior precisão em sweeps (ocorrem rápido)
            url = f'https://api.binance.com/api/v3/klines?symbol={sym}&interval=15m&limit={self.lookback + 5}'
            r = requests.get(url, timeout=5).json()
            
            candles = [{'high': float(c[2]), 'low': float(c[3]), 'close': float(c[4]), 'open': float(c[1])} for c in r]
            
            tipo_sweep, score, motivo = self.detectar_sweep(candles)
            preco_atual = candles[-1]['close']
            
            return tipo_sweep, score, motivo, preco_atual
            
        except Exception as e:
            logger.error(f"Erro no Liquidity Sweep: {e}")
            return "ERRO", 0.0, str(e), 0
