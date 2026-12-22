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
    print("🚀 BACKTESTING V4 - FILTROS AVANÇADOS")
    df = buscar_dados()
    
    # Indicadores
    df.ta.rsi(length=14, append=True)
    df.ta.bbands(length=20, append=True)
    df.ta.sma(length=200, append=True)
    df.ta.atr(length=14, append=True)
    df.ta.adx(length=14, append=True)
    df['vol_sma'] = df['volume'].rolling(20).mean() # Média de volume
    
    def gc(kw):
        return next((c for c in df.columns if kw in str(c)), None)
    
    sma = gc('SMA_200')
    rsi = gc('RSI')
    atr = gc('ATR')
    bbl = gc('BBL')
    bbu = gc('BBU')
    adx = gc('ADX')
    vol_sma = 'vol_sma'
    
    trades = 0
    wins = 0
    losses = 0
    lucro_r = 0
    max_dd = 0
    pico = 10000
    losses_seguidos = 0
    
    for i in range(200, len(df) - 25):
        row = df.iloc[i]
        
        # FILTRO 1: Volume (Só opera se volume > média)
        if row['volume'] < row[vol_sma]:
            continue
            
        # FILTRO 2: ADX (Só opera se houver tendência, ADX > 20)
        if row[adx] < 20:
            continue
            
        sinais = 0
        
        # === SETUP DE COMPRA ===
        if row['close'] > row[sma]:
            if row[rsi] < 45: sinais += 1
            if row['close'] < row[bbl]: sinais += 1
            
            if sinais >= 1: # Filtro de volume e ADX já garantem qualidade
                trades += 1
                
                # FILTRO 3: Gestão Dinâmica (Reduz risco após 2 losses)
                multiplicador_risco = 0.75 if losses_seguidos >= 2 else 1.5
                risco = row[atr] * multiplicador_risco
                
                stop = row['close'] - risco
                alvo = row['close'] + (risco * 2)
                
                futuro = df.iloc[i+1:i+21]
                bateu_stop = (futuro['low'] <= stop).any()
                bateu_alvo = (futuro['high'] >= alvo).any()
                
                if bateu_alvo:
                    wins += 1
                    lucro_r += 2
                    losses_seguidos = 0
                elif bateu_stop:
                    losses += 1
                    lucro_r -= 1
                    losses_seguidos += 1
                else:
                    trades -= 1
                    
        # === SETUP DE VENDA ===
        elif row['close'] < row[sma]:
            if row[rsi] > 55: sinais += 1
            if row['close'] > row[bbu]: sinais += 1
            
            if sinais >= 1:
                trades += 1
                multiplicador_risco = 0.75 if losses_seguidos >= 2 else 1.5
                risco = row[atr] * multiplicador_risco
                
                stop = row['close'] + risco
                alvo = row['close'] - (risco * 2)
                
                futuro = df.iloc[i+1:i+21]
                bateu_stop = (futuro['high'] >= stop).any()
                bateu_alvo = (futuro['low'] <= alvo).any()
                
                if bateu_alvo:
                    wins += 1
                    lucro_r += 2
                    losses_seguidos = 0
                elif bateu_stop:
                    losses += 1
                    lucro_r -= 1
                    losses_seguidos += 1
                else:
                    trades -= 1
        
        # Drawdown
        capital_sim = 10000 + (lucro_r * 100)
        if capital_sim > pico: pico = capital_sim
        dd = (pico - capital_sim) / pico * 100
        if dd > max_dd: max_dd = dd
    
    assertividade = (wins / trades * 100) if trades > 0 else 0
    
    print("\n" + "="*60)
    print("📊 RELATÓRIO BACKTESTING V4 - AVANÇADO")
    print("="*60)
    print(f"Trades válidos: {trades}")
    print(f"Vitórias: {wins} | Derrotas: {losses}")
    print(f"🎯 ASSERTIVIDADE: {assertividade:.1f}%")
    print(f"💰 Retorno: {lucro_r:+.1f}R")
    print(f"📉 Max Drawdown: {max_dd:.1f}%")
    print("="*60)
    print("✅ Filtros: Volume, ADX>20, Gestão Dinâmica (Half-risk após 2 losses)")

if __name__ == '__main__':
    rodar()
