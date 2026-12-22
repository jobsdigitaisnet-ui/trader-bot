import requests
import pandas as pd
import pandas_ta as ta
from datetime import datetime

def buscar_dados_historicos(simbolo='BTCUSDT', intervalo='1h', limite=1000):
    url = 'https://api.binance.com/api/v3/klines'
    params = {'symbol': simbolo, 'interval': intervalo, 'limit': limite}
    r = requests.get(url, params=params)
    data = r.json()
    df = pd.DataFrame(data, columns=['time', 'open', 'high', 'low', 'close', 'volume', 'close_time', 'quote_vol', 'trades', 'taker_buy_base', 'taker_buy_quote', 'ignore'])
    for col in ['open', 'high', 'low', 'close', 'volume']:
        df[col] = df[col].astype(float)
    return df

def rodar_backtest():
    print("🚀 INICIANDO BACKTESTING (1000 candles BTC/USDT 1h)...")
    df = buscar_dados_historicos()
    
    # Calcular Indicadores
    df.ta.rsi(length=14, append=True)
    df.ta.macd(append=True)
    df.ta.bbands(length=20, append=True)
    df.ta.adx(length=14, append=True)
    df.ta.atr(length=14, append=True)
    
    # Variáveis de controle
    capital = 10000
    trades = 0
    wins = 0
    losses = 0
    lucro_total = 0
    
    # Regras de Elite (Filtros)
    # 1. Só operar a favor da tendência macro (SMA 200)
    df.ta.sma(length=200, append=True)
    def get_col(kw): return next((c for c in df.columns if kw in str(c)), None)
    sma200_col = get_col('SMA_200')
    adx_col = get_col('ADX')
    rsi_col = get_col('RSI')
    atr_col = get_col('ATR')
    bb_low = get_col('BBL')
    bb_up = get_col('BBU')
    
    # Simulação (começa após 200 candles para SMA200 estabilizar)
    for i in range(200, len(df) - 1):
        row = df.iloc[i]
        next_row = df.iloc[i+1]
        
        sinais = 0
        direcao = None
        
        # Lógica de Compra (Confluência)
        if row['close'] > row[sma200_col]: # Filtro Elite: Só compra acima da SMA200
            if row[rsi_col] < 40: sinais += 1 # RSI sobrevendido
            if row['close'] < row[bb_low]: sinais += 1 # Bollinger inferior
            
            if sinais >= 2: # Reduzido para 2 para ter mais dados no teste
                direcao = 'COMPRA'
                
        # Lógica de Venda
        elif row['close'] < row[sma200_col]: # Filtro Elite: Só vende abaixo da SMA200
            if row[rsi_col] > 60: sinais += 1 # RSI sobrecomprado
            if row['close'] > row[bb_up]: sinais += 1 # Bollinger superior
            
            if sinais >= 2:
                direcao = 'VENDA'
                
        # Executar Trade Simulado
        if direcao:
            trades += 1
            risco = row[atr_col] * 1.5 # Stop de 1.5 ATR
            retorno = risco * 2 # Alvo de 2R
            
            if direcao == 'COMPRA':
                stop = row['close'] - risco
                alvo = row['close'] + retorno
                # Verifica resultado no próximo candle (simplificado)
                if next_row['low'] <= stop:
                    losses += 1
                    lucro_total -= risco
                elif next_row['high'] >= alvo:
                    wins += 1
                    lucro_total += retorno
            else:
                stop = row['close'] + risco
                alvo = row['close'] - retorno
                if next_row['high'] >= stop:
                    losses += 1
                    lucro_total -= risco
                elif next_row['low'] <= alvo:
                    wins += 1
                    lucro_total += retorno
                    
    # Resultados
    assertividade = (wins / trades * 100) if trades > 0 else 0
    
    print("\n" + "="*40)
    print("📊 RELATÓRIO DE BACKTESTING (SIMULAÇÃO)")
    print("="*40)
    print(f"Total de Trades: {trades}")
    print(f"Vitórias: {wins} | Derrotas: {losses}")
    print(f"🎯 ASSERTIVIDADE: {assertividade:.2f}%")
    print(f"💰 Lucro/Prejuízo Simulado (por unidade de risco): {lucro_total:.2f} R")
    print("="*40)
    print("⚠️ Nota: Teste baseado em confluência + filtro SMA200 (Tendência).")

if __name__ == '__main__':
    rodar_backtest()
