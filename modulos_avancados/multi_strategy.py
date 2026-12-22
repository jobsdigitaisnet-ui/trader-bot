import numpy as np
from loguru import logger

class MultiStrategyPortfolio:
    """Alocação dinâmica de pesos entre estratégias baseada em performance (Citadel)"""
    
    def __init__(self):
        # Pesos iniciais igualitários (20% para cada uma das 5 estratégias principais)
        self.estrategias = {
            'stat_arb': {'peso': 0.20, 'acertos': 0, 'total': 0},
            'regime': {'peso': 0.20, 'acertos': 0, 'total': 0},
            'sentiment': {'peso': 0.20, 'acertos': 0, 'total': 0},
            'patterns': {'peso': 0.20, 'acertos': 0, 'total': 0},
            'alpha': {'peso': 0.20, 'acertos': 0, 'total': 0}
        }
    
    def atualizar_pesos(self):
        """Rebalanceia os pesos: estratégias com melhor taxa de acerto ganham mais peso"""
        pesos_temp = {}
        for nome, dados in self.estrategias.items():
            if dados['total'] > 0:
                taxa_acerto = dados['acertos'] / dados['total']
                # Peso base (0.1) + bônus por performance (até 0.3)
                peso_calculado = 0.10 + (taxa_acerto * 0.30)
            else:
                peso_calculado = 0.20 # Peso padrão se não houver histórico
            
            pesos_temp[nome] = peso_calculado
        
        # Normaliza para que a soma dos pesos seja exatamente 1.0
        soma_pesos = sum(pesos_temp.values())
        for nome in self.estrategias:
            self.estrategias[nome]['peso'] = pesos_temp[nome] / soma_pesos

    def calcular_score_final(self, sinais):
        """
        Calcula o score final ponderado.
        'sinais' é um dict com os scores de cada módulo (ex: {'stat_arb': 1, 'alpha': -0.5})
        Retorna: score_final (-5 a +5), detalhes
        """
        self.atualizar_pesos()
        
        score_final = 0.0
        detalhes = []
        
        for nome, dados in self.estrategias.items():
            if nome in sinais:
                score_estrategia = sinais[nome]
                peso = dados['peso']
                contribuicao = score_estrategia * peso
                score_final += contribuicao
                
                detalhes.append(f"{nome.replace('_', ' ').title()}: {score_estrategia:+.2f} (peso {peso:.1%})")
        
        return score_final, detalhes

    def registrar_resultado(self, estrategia, foi_acerto):
        """Registra se uma estratégia acertou ou errou para ajustar pesos futuros"""
        if estrategia in self.estrategias:
            self.estrategias[estrategia]['total'] += 1
            if foi_acerto:
                self.estrategias[estrategia]['acertos'] += 1
