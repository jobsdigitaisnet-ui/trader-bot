import numpy as np
import requests
from loguru import logger

class DLPatternRecognition:
    """Reconhecimento de padrões de preço via estatística avançada (High-Flyer)"""
    
    def __init__(self):
        # Pesos e direções dos padrões reconhecidos
        self.padroes = {
            'double_bottom': {'peso': 2, 'direcao': 'ALTA', 'descricao': 'Fundo Duplo (Reversão de Baixa)'},
            'double_top': {'peso': -2, 'direcao': 'BAIXA', 'descricao': 'Topo Duplo (Reversão de Alta)'},
            'bull_flag': {'peso': 1, 'direcao': 'ALTA', 'descricao': 'Bandeira de Alta (Continuação)'},
            'bear_flag': {'peso': -1, 'direcao': 'BAIXA', 'descricao': 'Bandeira de Baixa (Continuação)'},
            'ascending_triangle': {'peso': 1.5, 'direcao': 'ALTA', 'descricao': 'Triângulo Ascendente'},
            'descending_triangle': {'peso': -1.5, 'direcao': 'BAIXA', 'descricao': 'Triângulo Descendente'}
        }
    
    def detectar_padroes(self, candles):
        """Analisa os últimos candles em busca de padrões estatísticos"""
        if len(candles) < 30:
            return []
        
        padroes_detectados = []
        closes = np.array([c['close'] for c in candles])
        lows = np.array([c['low'] for c in candles])
        highs = np.array([c['high'] for c in candles])
        
        # 1. Double Bottom (2 fundos com diferença < 1%)
        fundo1_idx = np.argmin(lows[-30:-15]) + (len(candles) - 30)
        fundo2_idx = np.argmin(lows[-15:]) + (len(candles) - 15)
        fundo1 = lows[fundo1_idx]
        fundo2 = lows[fundo2_idx]
        
        if abs(fundo1 - fundo2) / fundo1 < 0.015 and closes[-1] > fundo2 * 1.02:
            padroes_detectados.append('double_bottom')
        
        # 2. Double Top (2 topos com diferença < 1%)
        topo1_idx = np.argmax(highs[-30:-15]) + (len(candles) - 30)
        topo2_idx = np.argmax(highs[-15:]) + (len(candles) - 15)
        topo1 = highs[topo1_idx]
        topo2 = highs[topo2_idx]
        
        if abs(topo1 - topo2) / topo1 < 0.015 and closes[-1] < topo2 * 0.98:
            padroes_detectados.append('double_top')
        
        # 3. Bull Flag (Alta forte seguida de consolidação apertada)
        if len(candles) >= 20:
            alta_anterior = closes[-20] < closes[-10] and (closes[-10] - closes[-20]) / closes[-20] > 0.03
            consolidacao = (np.max(highs[-5:]) - np.min(lows[-5:])) / np.min(lows[-5:]) < 0.01
            if alta_anterior and consolidacao:
                padroes_detectados.append('bull_flag')
        
        # 4. Ascending Triangle (Topos planos, fundos subindo)
        if len(candles) >= 20:
            topos_recentes = highs[-10:]
            fundos_recentes = lows[-10:]
            if np.max(topos_recentes) - np.min(topos_recentes) < np.mean(topos_recentes) * 0.01: # Topos planos
                if fundos_recentes[-1] > fundos_recentes[0]: # Fundos subindo
                    padroes_detectados.append('ascending_triangle')

        return padroes_detectados
    
    def analisar_ativo(self, symbol='BTC-USDT'):
        """Busca dados e retorna o score de padrões"""
        try:
            sym = symbol.replace("-", "")
            url = f'https://api.binance.com/api/v3/klines?symbol={sym}&interval=1h&limit=50'
            r = requests.get(url, timeout=5).json()
            
            candles = [{'close': float(c[4]), 'high': float(c[2]), 'low': float(c[3])} for c in r]
            padroes = self.detectar_padroes(candles)
            
            score_total = 0
            nomes = []
            for p in padroes:
                if p in self.padroes:
                    score_total += self.padroes[p]['peso']
                    nomes.append(f"{p} ({self.padroes[p]['descricao']})")
            
            return score_total, nomes, candles[-1]['close']
            
        except Exception as e:
            logger.error(f"Erro no DL Patterns: {e}")
            return 0, ["Erro na busca de dados"], 0
