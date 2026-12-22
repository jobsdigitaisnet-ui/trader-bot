import numpy as np
from loguru import logger

class SmartDCA:
    """Sistema de Média de Preço Inteligente (Dollar Cost Averaging)"""
    
    def __init__(self, max_dca_levels=3, drop_trigger_pct=0.02, size_multiplier=1.5):
        self.max_dca_levels = max_dca_levels      # Máximo de compras adicionais (ex: 3)
        self.drop_trigger_pct = drop_trigger_pct  # Caiu 2%? Compra mais
        self.size_multiplier = size_multiplier    # Compra 1.5x o tamanho anterior
        
    def verificar_oportunidade(self, posicao, preco_atual):
        """
        Verifica se deve fazer uma compra de DCA.
        posicao: dict com 'preco_entrada', 'tamanho', 'dca_count', 'direcao'
        """
        if posicao.get('direcao') != 'COMPRA':
            return None  # DCA apenas para posições longas neste modelo
            
        if posicao.get('dca_count', 0) >= self.max_dca_levels:
            return None  # Atingiu o limite máximo de DCA
            
        # Calcula a queda percentual desde a entrada (ou último DCA)
        preco_referencia = posicao.get('ultimo_preco', posicao['preco_entrada'])
        queda = (preco_referencia - preco_atual) / preco_referencia
        
        if queda >= self.drop_trigger_pct:
            novo_tamanho = posicao['tamanho'] * self.size_multiplier
            novo_dca_count = posicao.get('dca_count', 0) + 1
            
            # Calcula o novo preço médio ponderado
            custo_total_anterior = posicao['preco_entrada'] * posicao['tamanho']
            custo_nova_compra = preco_atual * novo_tamanho
            novo_tamanho_total = posicao['tamanho'] + novo_tamanho
            novo_preco_medio = (custo_total_anterior + custo_nova_compra) / novo_tamanho_total
            
            logger.info(f"📉 DCA ATIVADO! Queda de {queda*100:.2f}% detectada.")
            logger.info(f"   ➜ Comprando +{novo_tamanho:.6f} @ ${preco_atual:.2f}")
            logger.info(f"   ➜ Novo Preço Médio: ${novo_preco_medio:.2f} (Nível {novo_dca_count}/{self.max_dca_levels})")
            
            return {
                'acao': 'DCA_BUY',
                'tamanho_compra': novo_tamanho,
                'novo_preco_medio': novo_preco_medio,
                'novo_tamanho_total': novo_tamanho_total,
                'novo_dca_count': novo_dca_count
            }
            
        return None

    def calcular_tp_dca(self, novo_preco_medio, atr, multiplo_tp=1.5):
        """Calcula o novo Take Profit baseado no preço médio do DCA"""
        # O TP deve ser pelo menos 1.5x o ATR acima do novo preço médio para cobrir fees e dar lucro
        tp_alvo = novo_preco_medio + (atr * multiplo_tp)
        return round(tp_alvo, 2)
