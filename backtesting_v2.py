import requests
import pandas as pd
import pandas_ta as ta

def buscar_dados(simbolo='BTCUSDT', intervalo='1h', limite=2000):
    url = 'https://api.binance.com/api/v3/klines'
    r = requests.get(url, params={'symbol': simbolo, 'interval': intervalo, 'limit': limite})
    data = r.json()
    df = pd.DataFrame(data, columns=['time','open','high','low','close','volume','ct','qv','trades','tbb','tbq','ign'])
    for c in ['open','high','low','close','volume']:
        df[c] = df[c].astype(float)
    return df

def rodar():
    print("🚀 BACKTESTING V2 (2000 candles BTC 1h)...")
    df = buscar_dados()
    
    df.ta.rsi(length=14, append=True)
    df.ta.bbands(length=20, append=True)
    df.ta.sma(length=200, append=True)
    df.ta.atr(length=14, append=True)
    
    def gc(kw):
        return next((c for c in df.columns if kw in str(c)), None)
    
    sma = gc('SMA_200')
    rsi = gc('RSI')
    atr = gc('ATR')
    bbl = gc('BBL')
    bbu = gc('BBU')
    
    capital = 10000
    trades = 0
    wins = 0
    losses = 0
    lucro_r = 0
    max_drawdown = 0
    pico = capital
    
    # Simular com look-ahead de 20 candles
    for i in range(200, len(df) - 25):
        row = df.iloc[i]
        sinais = 0
        
        # Setup de Compra
        if row['close'] > row[sma]:
            if row[rsi] < 45: sinais += 1
            if row['close'] < row[bbl]: sinais += 1
            if sinais >= 2:
                trades += 1
                risco = row[atr] * 1.5
                stop = row['close'] - risco
                alvo = row['close'] + (risco * 2)
                
                # Verificar próximos 20 candles
                futuro = df.iloc[i+1:i+21]
                bateu_stop = (futuro['low'] <= stop).any()
                bateu_alvo = (futuro['high'] >= alvo).any()
                
                if bateu_stop and not bateu_alvo:
                    losses += 1
                    lucro_r -= 1
                elif bateu_alvo:
                    wins += 1
                    lucro_r += 2
                else:
                    # Saiu no tempo (neutro)
                    trades -= 1
                    
        # Setup de Venda
        elif row['close'] < row[sma]:
            if row[rsi] > 55: sinais += 1
            if row['close'] > row[bbu]: sinais += 1
            if sinais >= 2:
                trades += 1
                risco = row[atr] * 1.5
                stop = row['close'] + risco
                alvo = row['close'] - (risco * 2)
                
                futuro = df.iloc[i+1:i+21]
                bateu_stop = (futuro['high'] >= stop).any()
                bateu_alvo = (futuro['low'] <= alvo).any()
                
                if bateu_stop and not bateu_alvo:
                    losses += 1
                    lucro_r -= 1
                elif bateu_alvo:
                    wins += 1
                    lucro_r += 2
                else:
                    trades -= 1
                    
        # Drawdown
        capital_sim = 10000 + (lucro_r * 100)
        if capital_sim > pico:
            pico = capital_sim
        dd = (pico - capital_sim) / pico * 100
        if dd > max_drawdown:
            max_drawdown = dd
    
    assertividade = (wins / trades * 100) if trades > 0 else 0
    
    print("\n" + "="*50)
    print("📊 RELATÓRIO BACKTESTING V2 (REALISTA)")
    print("="*50)
    print(f"Período: {len(df)} candles (1h)")
    print(f"Trades válidos: {trades}")
    print(f"Vitórias: {wins} | Derrotas: {losses}")
    print(f"🎯 ASSERTIVIDADE: {assertividade:.1f}%")
    print(f"💰 Retorno (em R): {lucro_r:+.1f}R")
    print(f"📉 Max Drawdown: {max_drawdown:.1f}%")
    print("="*50)
    print("⚠️ Look-ahead: 20 candles | R:R = 1:2")

if __name__ == '__main__':
    rodar()
