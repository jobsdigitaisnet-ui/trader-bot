from loguru import logger

class MarketStructure:
    def __init__(self, lookback=5):
        self.lookback = lookback
        self.estrutura = "NEUTRA"
        self.topos = []
        self.fundos = []
    
    def detectar_pivots(self, candles):
        if len(candles) < self.lookback * 2:
            return
        for i in range(self.lookback, len(candles) - self.lookback):
            highs = [candles[j]['high'] for j in range(i - self.lookback, i + self.lookback + 1)]
            if candles[i]['high'] == max(highs):
                self.topos.append({'preco': candles[i]['high'], 'idx': i})
            lows = [candles[j]['low'] for j in range(i - self.lookback, i + self.lookback + 1)]
            if candles[i]['low'] == min(lows):
                self.fundos.append({'preco': candles[i]['low'], 'idx': i})
        self.topos = self.topos[-10:]
        self.fundos = self.fundos[-10:]
    
    def analisar(self, candles):
        self.detectar_pivots(candles)
        if len(self.topos) < 2 or len(self.fundos) < 2:
            return "NEUTRA", "Dados insuficientes"
        ultimo_topo = self.topos[-1]['preco']
        topo_anterior = self.topos[-2]['preco']
        ultimo_fundo = self.fundos[-1]['preco']
        fundo_anterior = self.fundos[-2]['preco']
        if ultimo_topo > topo_anterior and ultimo_fundo > fundo_anterior:
            self.estrutura = "ALTA"
            return "ALTA", f"HH ({ultimo_topo:.0f} > {topo_anterior:.0f}) + HL ({ultimo_fundo:.0f} > {fundo_anterior:.0f})"
        elif ultimo_topo < topo_anterior and ultimo_fundo < fundo_anterior:
            self.estrutura = "BAIXA"
            return "BAIXA", f"LH ({ultimo_topo:.0f} < {topo_anterior:.0f}) + LL ({ultimo_fundo:.0f} < {fundo_anterior:.0f})"
        elif ultimo_topo > topo_anterior and ultimo_fundo < fundo_anterior:
            return "DISTRIBUICAO", "Topos subindo + fundos caindo"
        elif ultimo_topo < topo_anterior and ultimo_fundo > fundo_anterior:
            return "ACUMULACAO", "Topos caindo + fundos subindo"
        return "NEUTRA", "Estrutura indefinida"
