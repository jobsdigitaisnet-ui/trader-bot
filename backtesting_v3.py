import requests
import pandas as pd
import pandas_ta as ta

def buscar_dados(simbolo='BTCUSDT', intervalo='1h', limite=3000):
    url = 'https://api.binance.com/api/v3/klines'
    r = requests.get(url, params={'symbol': simbolo, 'interval': intervalo, 'limit': limite})
    data = r.json()
    df = pd.DataFrame(data, columns=['time','open','high','low','close','volume','ct','qv','trades','tbb','tbq','ign'])
    for c in ['open','high','low','close','volume']:
        df[c] = df[c].astype(float)
    return df

def detectar_order_block(df, i):
    """ICT Order Block: último candle de baixa antes de movimento forte de alta"""
    if i < 3: return False
    candle_ob = df.iloc[i-1]
    movimento = df.iloc[i]
    if candle_ob['close'] < candle_ob['open']:  # Candle de baixa
        if movimento['close'] > movimento['open'] and movimento['volume'] > df['volume'].iloc[i-5:i].mean() * 1.5:
            return True
    return False

def detectar_fvg(df, i):
    """Fair Value Gap: gap entre candle 1 e 3"""
    if i < 2: return False
    c1, c2, c3 = df.iloc[i-2], df.iloc[i-1], df.iloc[i]
    if c3['low'] > c1['high']:  # FVG de alta
        return True
    if c3['high'] < c1['low']:  # FVG de baixa
        return True
    return False

def detectar_spring(df, i):
    """Wyckoff Spring: falso rompimento de suporte"""
    if i < 5: return False
    suporte = df['low'].iloc[i-10:i-1].min()
    candle_atual = df.iloc[i]
    if candle_atual['low'] < suporte and candle_atual['close'] > suporte:
        return True
    return False

def rodar():
    print("🚀 BACKTESTING V3 - SETUPS DE ELITE (ICT + WYCKOFF)")
    df = buscar_dados(limite=3000)
    
    df.ta.rsi(length=14, append=True)
    df.ta.bbands(length=20, append=True)
    df.ta.sma(length=200, append=True)
    df.ta.atr(length=14, append=True)
    df.ta.adx(length=14, append=True)
    
    def gc(kw):
        return next((c for c in df.columns if kw in str(c)), None)
    
    sma = gc('SMA_200')
    rsi = gc('RSI')
    atr = gc('ATR')
    bbl = gc('BBL')
    bbu = gc('BBU')
    adx = gc('ADX')
    
    trades = 0
    wins = 0
    losses = 0
    lucro_r = 0
    max_dd = 0
    pico = 10000
    
    for i in range(200, len(df) - 25):
        row = df.iloc[i]
        sinais = 0
        setup_tipo = ""
        
        # === SETUP DE COMPRA ===
        if row['close'] > row[sma]:
            # ICT Order Block
            if detectar_order_block(df, i):
                sinais += 1
                setup_tipo += "OB "
            # ICT FVG
            if detectar_fvg(df, i):
                sinais += 1
                setup_tipo += "FVG "
            # Wyckoff Spring
            if detectar_spring(df, i):
                sinais += 1
                setup_tipo += "Spring "
            # RSI sobrevendido
            if row[rsi] < 45:
                sinais += 1
            # Bollinger inferior
            if row['close'] < row[bbl]:
                sinais += 1
                
            if sinais >= 2:
                trades += 1
                risco = row[atr] * 1.5
                stop = row['close'] - risco
                alvo = row['close'] + (risco * 2)
                
                futuro = df.iloc[i+1:i+21]
                bateu_stop = (futuro['low'] <= stop).any()
                bateu_alvo = (futuro['high'] >= alvo).any()
                
                if bateu_alvo:
                    wins += 1
                    lucro_r += 2
                elif bateu_stop:
                    losses += 1
                    lucro_r -= 1
                else:
                    trades -= 1
                    
        # === SETUP DE VENDA ===
        elif row['close'] < row[sma]:
            if detectar_order_block(df, i):
                sinais += 1
                setup_tipo += "OB "
            if detectar_fvg(df, i):
                sinais += 1
                setup_tipo += "FVG "
            if row[rsi] > 55:
                sinais += 1
            if row['close'] > row[bbu]:
                sinais += 1
                
            if sinais >= 2:
                trades += 1
                risco = row[atr] * 1.5
                stop = row['close'] + risco
                alvo = row['close'] - (risco * 2)
                
                futuro = df.iloc[i+1:i+21]
                bateu_stop = (futuro['high'] >= stop).any()
                bateu_alvo = (futuro['low'] <= alvo).any()
                
                if bateu_alvo:
                    wins += 1
                    lucro_r += 2
                elif bateu_stop:
                    losses += 1
                    lucro_r -= 1
                else:
                    trades -= 1
        
        # Drawdown
        capital_sim = 10000 + (lucro_r * 100)
        if capital_sim > pico:
            pico = capital_sim
        dd = (pico - capital_sim) / pico * 100
        if dd > max_dd:
            max_dd = dd
    
    assertividade = (wins / trades * 100) if trades > 0 else 0
    
    print("\n" + "="*60)
    print("📊 RELATÓRIO BACKTESTING V3 - ELITE (ICT + WYCKOFF)")
    print("="*60)
    print(f"Período: {len(df)} candles (1h) = ~{len(df)//24} dias")
    print(f"Trades válidos: {trades}")
    print(f"Vitórias: {wins} | Derrotas: {losses}")
    print(f"🎯 ASSERTIVIDADE: {assertividade:.1f}%")
    print(f"💰 Retorno: {lucro_r:+.1f}R")
    print(f"📉 Max Drawdown: {max_dd:.1f}%")
    print(f"📈 Trades/dia: {trades/(len(df)//24):.2f}")
    print("="*60)
    print("✅ Setups: ICT Order Block, FVG, Wyckoff Spring + Filtros Clássicos")

if __name__ == '__main__':
    rodar()
