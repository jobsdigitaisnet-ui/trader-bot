import json
import os
from datetime import datetime
from loguru import logger
from memoria_operacoes import MemoriaOperacoes

ARQUIVO_AUTOCRITICA = "/home/userland/central_digital/logs/autocritica.json"
ARQUIVO_SUGESTOES = "/home/userland/central_digital/trader/sugestoes_melhoria.txt"

class Autocritica:
    def __init__(self):
        self.memoria = MemoriaOperacoes()
        self.relatorios = self._carregar_relatorios()
    def _carregar_relatorios(self):
        if os.path.exists(ARQUIVO_AUTOCRITICA):
            with open(ARQUIVO_AUTOCRITICA, 'r') as f:
                return json.load(f)
        return []
    def _salvar_relatorio(self, relatorio):
        self.relatorios.append(relatorio)
        with open(ARQUIVO_AUTOCRITICA, 'w') as f:
            json.dump(self.relatorios, f, indent=2, ensure_ascii=False)
    def analisar_desempenho(self):
        stats = self.memoria.estatisticas()
        operacoes = self.memoria.operacoes
        fechadas = [o for o in operacoes if o.get('resultado') in ['sucesso', 'fracasso']]
        if len(fechadas) < 10:
            logger.info("Autocritica: Dados insuficientes (menos de 10 operacoes)")
            return None
        recentes = fechadas[-20:]
        sucessos_recentes = sum(1 for o in recentes if o['resultado'] == 'sucesso')
        taxa_recente = (sucessos_recentes / len(recentes) * 100) if recentes else 0
        erros_por_regime = {}
        erros_por_sinais = {}
        for op in recentes:
            if op['resultado'] == 'fracasso':
                regime = op.get('regime', 'DESCONHECIDO')
                erros_por_regime[regime] = erros_por_regime.get(regime, 0) + 1
                sinais = tuple(op.get('sinais', []))
                erros_por_sinais[sinais] = erros_por_sinais.get(sinais, 0) + 1
        sequencias_perda = 0
        max_sequencia = 0
        for op in recentes:
            if op['resultado'] == 'fracasso':
                sequencias_perda += 1
                max_sequencia = max(max_sequencia, sequencias_perda)
            else:
                sequencias_perda = 0
        relatorio = {
            "timestamp": datetime.now().isoformat(),
            "total_operacoes": stats['total'],
            "taxa_acerto_geral": stats['taxa_acerto'],
            "taxa_acerto_recente": taxa_recente,
            "lucro_total": stats['lucro_total'],
            "erros_por_regime": erros_por_regime,
            "erros_por_sinais": {str(k): v for k, v in erros_por_sinais.items()},
            "max_sequencia_perdas": max_sequencia,
            "nivel_desempenho": self._classificar_desempenho(taxa_recente)
        }
        self._salvar_relatorio(relatorio)
        sugestoes = self._gerar_sugestoes(relatorio)
        logger.info(f"Autocritica concluida | Taxa recente: {taxa_recente:.1f}% | Nivel: {relatorio['nivel_desempenho']}")
        return relatorio, sugestoes
    def _classificar_desempenho(self, taxa):
        if taxa >= 70:
            return "EXCELENTE"
        elif taxa >= 60:
            return "BOM"
        elif taxa >= 50:
            return "REGULAR"
        else:
            return "CRITICO"
    def _gerar_sugestoes(self, relatorio):
        sugestoes = []
        if relatorio['taxa_acerto_recente'] < 50:
            sugestoes.append("Taxa de acerto recente abaixo de 50%. Considerar aumentar confluencia minima de 3 para 4 sinais.")
        if relatorio['erros_por_regime']:
            regime_mais_erro = max(relatorio['erros_por_regime'], key=relatorio['erros_por_regime'].get)
            sugestoes.append(f"Maior numero de erros no regime '{regime_mais_erro}'. Revisar logica de operacao neste regime.")
        if relatorio['max_sequencia_perdas'] >= 3:
            sugestoes.append(f"Sequencia de {relatorio['max_sequencia_perdas']} perdas detectada. Implementar pausa obrigatoria apos 2 losses.")
        if relatorio['lucro_total'] < 0:
            sugestoes.append("Lucro total negativo. Revisar relacao Risco/Retorno (atual 1:2, considerar 1:3).")
        if relatorio['nivel_desempenho'] == "EXCELENTE":
            sugestoes.append("Desempenho excelente. Manter estrategia e considerar reduzir risco para proteger ganhos.")
        elif relatorio['nivel_desempenho'] == "BOM":
            sugestoes.append("Bom desempenho. Focar em reduzir falsos positivos com filtros adicionais de volume.")
        with open(ARQUIVO_SUGESTOES, 'w') as f:
            f.write(f"=== RELATORIO DE AUTOCRITICA - {datetime.now().strftime('%d/%m/%Y %H:%M')} ===\n\n")
            f.write(f"Taxa geral: {relatorio['taxa_acerto_geral']:.1f}%\n")
            f.write(f"Taxa recente (ultimas 20): {relatorio['taxa_acerto_recente']:.1f}%\n")
            f.write(f"Lucro total: ${relatorio['lucro_total']:.2f}\n")
            f.write(f"Nivel: {relatorio['nivel_desempenho']}\n\n")
            f.write("=== SUGESTOES DE MELHORIA ===\n\n")
            for i, sug in enumerate(sugestoes, 1):
                f.write(f"{i}. {sug}\n")
        return sugestoes

def rodar_autocritica():
    autocritica = Autocritica()
    resultado = autocritica.analisar_desempenho()
    if resultado:
        relatorio, sugestoes = resultado
        if sugestoes:
            logger.info("SUGESTOES DE MELHORIA:")
            for i, sug in enumerate(sugestoes, 1):
                logger.info(f"   {i}. {sug}")
    else:
        logger.info("Aguardando mais dados para autocrítica (minimo 10 operacoes)")

if __name__ == '__main__':
    rodar_autocritica()
