with open('backtesting.py', 'r') as f:
    code = f.read()

old = """sma200_col = [c for c in df.columns if 'SMA_200' in str(c)][0]
    adx_col = [c for c in df.columns if 'ADX_14' in str(c)][0]
    rsi_col = [c for c in df.columns if 'RSI' in str(c)][0]
    atr_col = [c for c in df.columns if 'ATR_14' in str(c)][0]"""

new = """def get_col(kw): return next((c for c in df.columns if kw in str(c)), None)
    sma200_col = get_col('SMA_200')
    adx_col = get_col('ADX')
    rsi_col = get_col('RSI')
    atr_col = get_col('ATR')
    bb_low = get_col('BBL')
    bb_up = get_col('BBU')"""

code = code.replace(old, new)
code = code.replace("row[[c for c in df.columns if 'BBL_20' in str(c)][0]]", "row[bb_low]")
code = code.replace("row[[c for c in df.columns if 'BBU_20' in str(c)][0]]", "row[bb_up]")

with open('backtesting.py', 'w') as f:
    f.write(code)
print("✅ Colunas corrigidas.")
