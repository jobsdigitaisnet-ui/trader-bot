import pandas as pd
import pandas_ta as ta
from loguru import logger

class EnhancedTrailingStop:
    """Trailing stop dinâmico baseado em ATR"""
    
    def __init__(self, atr_multiplier=2.0):
        self.atr_multiplier = atr_multiplier
        self.posicoes = {}
    
    def calcular_atr(self, candles, period=14):
        df = pd.DataFrame(candles)
        df.ta.atr(length=period, append=True)
        atr_col = [col for col in df.columns if 'ATR' in col][0]
        return df[atr_col].iloc[-1]
    
    def atualizar_stop(self, symbol, preco_atual, candles):
        if symbol not in self.posicoes:
            return None
        
        pos = self.posicoes[symbol]
        atr = self.calcular_atr(candles)
        
        # Calcula novo stop baseado no ATR
        if pos['direcao'] == 'COMPRA':
            novo_stop = preco_atual - (atr * self.atr_multiplier)
            if novo_stop > pos['stop_atual']:
                pos['stop_atual'] = novo_stop
                logger.info(f"🔄 Trailing Stop atualizado (ATR): {symbol} -> ${novo_stop:.2f}")
        
        return pos['stop_atual']
    
    def registrar_posicao(self, symbol, preco_entrada, direcao, candles):
        atr = self.calcular_atr(candles)
        stop_inicial = preco_entrada - (atr * self.atr_multiplier) if direcao == 'COMPRA' else preco_entrada + (atr * self.atr_multiplier)
        
        self.posicoes[symbol] = {
            'direcao': direcao,
            'preco_entrada': preco_entrada,
            'stop_atual': stop_inicial,
            'atr_inicial': atr
        }
        
        logger.info(f"📍 Enhanced Trailing Stop registrado: {symbol} @ ${stop_inicial:.2f} (ATR: ${atr:.2f})")
    
    def remover_posicao(self, symbol):
        if symbol in self.posicoes:
            del self.posicoes[symbol]
