import requests
from loguru import logger

class OrderBookImbalance:
    """Analisa pressão compradora/vendedora no order book"""
    
    def __init__(self, levels=5):
        self.levels = levels
    
    def analisar_order_book(self, symbol='BTC-USDT'):
        try:
            sym = symbol.replace("-", "")
            url = f'https://api.binance.com/api/v3/depth?symbol={sym}&limit=20'
            r = requests.get(url, timeout=5).json()
            
            # Soma volume dos 5 melhores níveis de compra e venda
            bid_volume = sum(float(b[1]) for b in r['bids'][:self.levels])
            ask_volume = sum(float(a[1]) for a in r['asks'][:self.levels])
            
            total = bid_volume + ask_volume
            if total == 0:
                return 0.0, "NEUTRO", "Order book vazio"
            
            # Calcula imbalance (-1 a +1)
            imbalance = (bid_volume - ask_volume) / total
            
            # Classifica
            if imbalance > 0.3:
                classificacao = "FORTE_COMPRA"
            elif imbalance > 0.1:
                classificacao = "COMPRA"
            elif imbalance < -0.3:
                classificacao = "FORTE_VENDA"
            elif imbalance < -0.1:
                classificacao = "VENDA"
            else:
                classificacao = "NEUTRO"
            
            motivo = f"Bid: {bid_volume:.2f} | Ask: {ask_volume:.2f} | Imbalance: {imbalance:+.2f}"
            
            return imbalance, classificacao, motivo
            
        except Exception as e:
            logger.error(f"Erro no Order Book: {e}")
            return 0.0, "ERRO", str(e)
