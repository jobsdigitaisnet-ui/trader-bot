import json
import os
from loguru import logger

class AprendizadoHistorico:
    def __init__(self, arquivo_historico='/home/userland/central_digital/trader/historico_operacoes.json'):
        self.arquivo = arquivo_historico
        self.historico = self._carregar_historico()
        self.parametros_otimos = self._analisar_historico()

    def _carregar_historico(self):
        if os.path.exists(self.arquivo):
            with open(self.arquivo, 'r') as f:
                return json.load(f)
        return []

    def registrar_operacao(self, operacao):
        self.historico.append(operacao)
        self._salvar_historico()
        if len(self.historico) % 10 == 0:
            self.parametros_otimos = self._analisar_historico()
            logger.info(f"Parametros atualizados: {len(self.historico)} ops")

    def _salvar_historico(self):
        with open(self.arquivo, 'w') as f:
            json.dump(self.historico, f, indent=2)

    def _analisar_historico(self):
        if len(self.historico) < 10:
            return self._parametros_padrao()
        lucrativas = [op for op in self.historico if op.get('lucro', 0) > 0]
        if not lucrativas:
            return self._parametros_padrao()
        return {
            'melhor_horario': self._analisar_horario(lucrativas),
            'melhor_sentimento': self._analisar_sentimento(lucrativas),
            'melhor_confluencia': self._analisar_confluencia(lucrativas),
            'taxa_acerto': len(lucrativas) / len(self.historico)
        }

    def _analisar_horario(self, ops):
        horarios = [op.get('hora', '') for op in ops]
        if not horarios:
            return 'qualquer'
        contagem = {}
        for h in horarios:
            hora = h.split(':')[0] if ':' in h else h
            contagem[hora] = contagem.get(hora, 0) + 1
        return max(contagem, key=contagem.get) if contagem else 'qualquer'

    def _analisar_sentimento(self, ops):
        sentimentos = [op.get('sentimento', 0) for op in ops if op.get('sentimento')]
        if not sentimentos:
            return 50
        return int(sum(sentimentos) / len(sentimentos))

    def _analisar_confluencia(self, ops):
        confluencias = [op.get('confluencia', 0) for op in ops if op.get('confluencia')]
        if not confluencias:
            return 2
        return max(2, int(sum(confluencias) / len(confluencias)))

    def _parametros_padrao(self):
        return {'melhor_horario': 'qualquer', 'melhor_sentimento': 50, 'melhor_confluencia': 2, 'taxa_acerto': 0.5}

    def deve_operar_agora(self, hora_atual, sentimento, confluencia):
        hora = hora_atual.split(':')[0] if ':' in hora_atual else hora_atual
        if self.parametros_otimos['melhor_horario'] != 'qualquer':
            if hora != self.parametros_otimos['melhor_horario']:
                return False
        if abs(sentimento - self.parametros_otimos['melhor_sentimento']) > 20:
            return False
        if confluencia < self.parametros_otimos['melhor_confluencia']:
            return False
        return True
