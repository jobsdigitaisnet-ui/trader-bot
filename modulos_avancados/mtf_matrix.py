from loguru import logger

class MTFConfluence:
    def __init__(self):
        self.timeframes = ['15m', '1h', '4h']
        self.sinais = {}
    
    def registrar_sinal(self, timeframe, direcao, forca=1):
        if timeframe not in self.sinais:
            self.sinais[timeframe] = []
        self.sinais[timeframe].append({'direcao': direcao, 'forca': forca})
    
    def analisar(self):
        score = 0
        detalhes = []
        for tf in self.timeframes:
            if tf in self.sinais and self.sinais[tf]:
                ultimo = self.sinais[tf][-1]
                if ultimo['direcao'] == 'ALTA':
                    score += ultimo['forca']
                    detalhes.append(f"{tf}: ALTA (+{ultimo['forca']})")
                elif ultimo['direcao'] == 'BAIXA':
                    score -= ultimo['forca']
                    detalhes.append(f"{tf}: BAIXA (-{ultimo['forca']})")
                else:
                    detalhes.append(f"{tf}: NEUTRO (0)")
        if score >= 2:
            return score, "FORTE_ALTA", detalhes
        elif score <= -2:
            return score, "FORTE_BAIXA", detalhes
        elif score > 0:
            return score, "ALTA", detalhes
        elif score < 0:
            return score, "BAIXA", detalhes
        else:
            return score, "NEUTRO", detalhes
    
    def limpar(self):
        self.sinais = {}
