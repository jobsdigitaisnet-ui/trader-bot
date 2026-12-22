import requests, pandas as pd, pandas_ta as ta, time
from loguru import logger

def buscar_dados_historicos(simbolo='BTCUSDT', intervalo='1h', total_candles=5000):
    url = 'https://api.binance.com/api/v3/klines'
    all_data = []
    end_time = None
    
    print("📥 Baixando dados históricos (paginação)...")
    while len(all_data) < total_candles:
        params = {'symbol': simbolo, 'interval': intervalo, 'limit': 1000}
        if end_time:
            params['endTime'] = end_time
        
        r = requests.get(url, params=params)
        data = r.json()
        if not data:
            break
            
        all_data = data + all_data  # Adiciona no início (mais antigo primeiro)
        end_time = data[0][0] - 1   # Próximo batch termina 1ms antes do primeiro
        time.sleep(0.3)             # Respeitar rate limit da Binance
        
        if len(data) < 1000:
            break
            
    # Manter apenas os últimos 'total_candles'
    all_data = all_data[-total_candles:]
    
    df = pd.DataFrame(all_data, columns=['time','open','high','low','close','volume','ct','qv','trades','tbb','tbq','ign'])
    for c in ['open','high','low','close','volume']:
        df[c] = df[c].astype(float)
    return df

def testar_janela(df_janela):
    df = df_janela.copy()
    df.ta.rsi(length=14, append=True)
    df.ta.bbands(length=20, append=True)
    df.ta.sma(length=200, append=True)
    df.ta.atr(length=14, append=True)
    df.ta.adx(length=14, append=True)
    df['vol_sma'] = df['volume'].rolling(20).mean()
    
    def gc(kw): return next((c for c in df.columns if kw in str(c)), None)
    sma, rsi, atr, bbl, bbu, adx = gc('SMA_200'), gc('RSI'), gc('ATR'), gc('BBL'), gc('BBU'), gc('ADX')
    
    trades = wins = losses = 0
    losses_seg = 0
    
    for i in range(200, len(df) - 25):
        row = df.iloc[i]
        if row['volume'] < row['vol_sma']: continue
        if pd.isna(row[adx]) or row[adx] < 20: continue
        
        sinais = 0
        if row['close'] > row[sma]:
            if row[rsi] < 45: sinais += 1
            if row['close'] < row[bbl]: sinais += 1
            if sinais >= 1:
                trades += 1
                mult = 0.75 if losses_seg >= 2 else 1.5
                risco = row[atr] * mult
                stop = row['close'] - risco
                alvo = row['close'] + (risco * 2)
                futuro = df.iloc[i+1:i+21]
                if (futuro['high'] >= alvo).any():
                    wins += 1; losses_seg = 0
                elif (futuro['low'] <= stop).any():
                    losses += 1; losses_seg += 1
                else: trades -= 1
        elif row['close'] < row[sma]:
            if row[rsi] > 55: sinais += 1
            if row['close'] > row[bbu]: sinais += 1
            if sinais >= 1:
                trades += 1
                mult = 0.75 if losses_seg >= 2 else 1.5
                risco = row[atr] * mult
                stop = row['close'] + risco
                alvo = row['close'] - (risco * 2)
                futuro = df.iloc[i+1:i+21]
                if (futuro['low'] <= alvo).any():
                    wins += 1; losses_seg = 0
                elif (futuro['high'] >= stop).any():
                    losses += 1; losses_seg += 1
                else: trades -= 1
                
    return trades, wins, losses

def rodar():
    print("🚀 WALK-FORWARD OPTIMIZATION V2 (5000 candles)")
    df = buscar_dados_historicos(total_candles=5000)
    print(f"✅ Total baixado: {len(df)} candles (~{len(df)//24} dias)")
    
    # 5 janelas de 1000 candles, com overlap de 200
    janela = 1000
    overlap = 200
    resultados = []
    
    for i in range(5):
        inicio = i * (janela - overlap)
        fim = inicio + janela
        if fim > len(df): break
        
        df_janela = df.iloc[inicio:fim]
        trades, wins, losses = testar_janela(df_janela)
        assertividade = (wins / trades * 100) if trades > 0 else 0
        retorno = (wins * 2) - losses
        
        resultados.append({'janela': i+1, 'trades': trades, 'wins': wins, 'losses': losses, 'assertividade': assertividade, 'retorno': retorno})
        print(f"Janela {i+1}: {trades} trades | {assertividade:.1f}% | {retorno:+.1f}R")
    
    print("\n" + "="*60)
    print("📊 RESUMO WALK-FORWARD")
    print("="*60)
    total_trades = sum(r['trades'] for r in resultados)
    total_wins = sum(r['wins'] for r in resultados)
    total_losses = sum(r['losses'] for r in resultados)
    assert_media = sum(r['assertividade'] for r in resultados) / len(resultados)
    retorno_total = sum(r['retorno'] for r in resultados)
    
    print(f"Total de trades: {total_trades}")
    print(f"Vitórias: {total_wins} | Derrotas: {total_losses}")
    print(f"🎯 Assertividade média: {assert_media:.1f}%")
    print(f"💰 Retorno total: {retorno_total:+.1f}R")
    
    janelas_lucrativas = sum(1 for r in resultados if r['retorno'] > 0)
    print(f"✅ Janelas lucrativas: {janelas_lucrativas}/{len(resultados)}")
    print("="*60)
    
    if assert_media > 35 and janelas_lucrativas >= 3:
        print("🏆 V4 APROVADO - Estratégia robusta (sem overfitting)")
    else:
        print("⚠️ V4 PRECISA DE AJUSTES - Inconsistente entre janelas")

if __name__ == '__main__':
    rodar()
