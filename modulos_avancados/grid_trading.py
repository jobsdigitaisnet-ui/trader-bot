import pandas as pd
import pandas_ta as ta
import requests
from loguru import logger

class GridTradingBot:
    """Grid Trading com ATR Dinâmico (Inspirado no 3Commas)"""
    
    def __init__(self, num_grids=10, risk_per_grid=0.005):
        self.num_grids = num_grids
        self.risk_per_grid = risk_per_grid
        self.grids_ativos = []
    
    def analisar_ativo(self, symbol='BTC-USDT'):
        try:
            sym = symbol.replace("-", "")
            url = f'https://api.binance.com/api/v3/klines?symbol={sym}&interval=1h&limit=50'
            r = requests.get(url, timeout=5).json()
            
            # Cria DataFrame com nomes de colunas padrão
            df = pd.DataFrame(r, columns=['time', 'open', 'high', 'low', 'close', 'volume', 'close_time', 'qav', 'num_trades', 'taker_base_vol', 'taker_quote_vol', 'ignore'])
            df['open'] = df['open'].astype(float)
            df['high'] = df['high'].astype(float)
            df['low'] = df['low'].astype(float)
            df['close'] = df['close'].astype(float)
            
            # Calcula ATR usando pandas_ta (100% confiável)
            df.ta.atr(length=14, append=True)
            atr_col = [col for col in df.columns if 'ATR' in col][0]
            
            preco_atual = df['close'].iloc[-1]
            atr = df[atr_col].iloc[-1]
            
            # Cria as grades
            grid_spacing = atr * 0.5  # 50% do ATR entre cada grade
            self.grids_ativos = []
            
            for i in range(-self.num_grids, self.num_grids + 1):
                if i == 0:
                    continue
                preco_grade = preco_atual + (i * grid_spacing)
                lado = 'buy' if i < 0 else 'sell'
                
                self.grids_ativos.append({
                    'preco': round(preco_grade, 2),
                    'lado': lado,
                    'distancia_percentual': round(abs(i * grid_spacing / preco_atual * 100), 2),
                    'executado': False
                })
            
            return self.grids_ativos, preco_atual, atr
            
        except Exception as e:
            logger.error(f"Erro no Grid Trading: {e}")
            return [], 0, 0
