from loguru import logger
from datetime import datetime

class ProtecaoDrawdown:
    def __init__(self, capital_inicial, max_drawdown_diario=0.05, max_perdas_seguidas=3):
        self.capital_inicial = capital_inicial
        self.capital_atual = capital_inicial
        self.max_drawdown_diario = max_drawdown_diario
        self.max_perdas_seguidas = max_perdas_seguidas
        self.perdas_seguidas = 0
        self.operacoes_hoje = []
        self.data_ultima_operacao = datetime.now().date()
        self.parado = False
        self.motivo_parada = ""

    def registrar_operacao(self, lucro):
        self.capital_atual += lucro
        self.operacoes_hoje.append({'lucro': lucro, 'hora': datetime.now()})
        if lucro > 0:
            self.perdas_seguidas = 0
        else:
            self.perdas_seguidas += 1
        self._verificar_drawdown_diario()
        self._verificar_perdas_seguidas()

    def _verificar_drawdown_diario(self):
        hoje = datetime.now().date()
        if hoje != self.data_ultima_operacao:
            self.operacoes_hoje = []
            self.data_ultima_operacao = hoje
            self.parado = False
            self.motivo_parada = ""
            logger.info("Novo dia. Contadores resetados.")
            return
        lucro_hoje = sum(op['lucro'] for op in self.operacoes_hoje)
        drawdown = abs(min(0, lucro_hoje)) / self.capital_inicial
        if drawdown >= self.max_drawdown_diario:
            self.parado = True
            self.motivo_parada = f"Drawdown diario: {drawdown*100:.1f}%"
            logger.warning(f"PARADO: {self.motivo_parada}")

    def _verificar_perdas_seguidas(self):
        if self.perdas_seguidas >= self.max_perdas_seguidas:
            self.parado = True
            self.motivo_parada = f"{self.perdas_seguidas} perdas seguidas"
            logger.warning(f"PARADO: {self.motivo_parada}")

    def pode_operar(self):
        if self.parado:
            logger.info(f"Sistema parado: {self.motivo_parada}")
            return False
        return True

    def get_status(self):
        return {
            'capital_atual': self.capital_atual,
            'drawdown_total': (self.capital_inicial - self.capital_atual) / self.capital_inicial,
            'perdas_seguidas': self.perdas_seguidas,
            'operacoes_hoje': len(self.operacoes_hoje),
            'parado': self.parado,
            'motivo': self.motivo_parada
        }
