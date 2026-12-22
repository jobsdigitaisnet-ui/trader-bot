import requests
from loguru import logger

class FiltroVolume:
    def __init__(self, exchange=None, min_volume_usd=100000):
        self.exchange = exchange
        self.min_volume_usd = min_volume_usd

    def verificar_liquidez(self, symbol):
        try:
            # Converte BTCUSDT -> BTC-USDT para OKX, mas usa Binance para dados públicos
            symbol_binance = symbol.replace('-', '')  # Garante formato Binance
            
            # Busca ticker da Binance (dados públicos, sem autenticação)
            url = f'https://api.binance.com/api/v3/ticker/24hr?symbol={symbol_binance}'
            r = requests.get(url, timeout=5)
            r.raise_for_status()
            ticker = r.json()
            volume_usd = float(ticker.get('quoteVolume', 0))
            
            # Busca order book da Binance para calcular spread
            url_book = f'https://api.binance.com/api/v3/depth?symbol={symbol_binance}&limit=5'
            r2 = requests.get(url_book, timeout=5)
            r2.raise_for_status()
            orderbook = r2.json()
            
            best_bid = float(orderbook['bids'][0][0]) if orderbook['bids'] else 0
            best_ask = float(orderbook['asks'][0][0]) if orderbook['asks'] else 0
            
            if best_bid == 0 or best_ask == 0:
                return False, 0, 0
            
            spread = ((best_ask - best_bid) / best_bid) * 100
            pode_operar = volume_usd >= self.min_volume_usd and spread < 0.1
            
            if not pode_operar:
                logger.warning(f"Liquidez baixa: Vol=${volume_usd:.0f}, Spread={spread:.3f}%")
            else:
                logger.info(f"✅ Liquidez OK: Vol=${volume_usd:.0f}, Spread={spread:.3f}%")
            
            return pode_operar, volume_usd, spread
        except Exception as e:
            logger.error(f"Erro liquidez: {e}")
            return False, 0, 0
