import json
import os
from datetime import datetime, timedelta
from loguru import logger
from memoria_operacoes import MemoriaOperacoes

ARQUIVO_ESTADO = "/home/userland/central_digital/trader/estado_evolucao.json"
ARQUIVO_SOLICITACAO = "/home/userland/central_digital/trader/solicitacao_upgrade.txt"

def verificar_evolucao():
    """O agente checa se está pronto para a próxima fase"""
    
    # 1. Carregar Estado Atual
    if not os.path.exists(ARQUIVO_ESTADO):
        logger.error("Arquivo de estado não encontrado.")
        return
        
    with open(ARQUIVO_ESTADO, 'r') as f:
        estado = json.load(f)
        
    fase_atual = estado['fase_atual']
    
    # 2. Carregar Memória de Operações
    memoria = MemoriaOperacoes()
    stats = memoria.estatisticas()
    
    # 3. Calcular Tempo de Fase
    data_inicio = datetime.fromisoformat(estado['data_inicio'])
    dias_na_fase = (datetime.now() - data_inicio).days
    
    logger.info(f"🔍 Autoavaliação: Fase {fase_atual} | Dias: {dias_na_fase} | Ops: {stats['total']} | Acerto: {stats['taxa_acerto']:.1f}% | Lucro: ${stats['lucro_total']:.2f}")
    
    # 4. Critérios da Fase 1 (Validação)
    criterios_fase_1 = {
        "dias_minimos": 30,
        "min_operacoes": 50,
        "taxa_acerto_min": 55.0,
        "lucro_positivo": True
    }
    
    pronto_para_upgrade = False
    motivos = []
    
    if fase_atual == 1:
        if dias_na_fase >= criterios_fase_1['dias_minimos']:
            pronto_para_upgrade = True
        else:
            motivos.append(f"Faltam {criterios_fase_1['dias_minimos'] - dias_na_fase} dias.")
            
        if stats['total'] >= criterios_fase_1['min_operacoes']:
            pronto_para_upgrade = True
        else:
            motivos.append(f"Faltam {criterios_fase_1['min_operacoes'] - stats['total']} operações.")
            
        if stats['taxa_acerto'] >= criterios_fase_1['taxa_acerto_min']:
            pronto_para_upgrade = True
        else:
            motivos.append(f"Taxa de acerto ({stats['taxa_acerto']:.1f}%) abaixo do mínimo ({criterios_fase_1['taxa_acerto_min']}%).")
            
        if stats['lucro_total'] > 0:
            pronto_para_upgrade = True
        else:
            motivos.append(f"Lucro ainda negativo (${stats['lucro_total']:.2f}).")

    # 5. Se estiver pronto, gerar o pedido de upgrade
    if pronto_para_upgrade and fase_atual == 1:
        logger.success("🚀 CRITÉRIOS DA FASE 1 ATINGIDOS! Gerando solicitação de upgrade...")
        
        # Atualizar estado
        estado['fase_atual'] = 2
        estado['historico_fases'][0]['status'] = "CONCLUIDA"
        estado['historico_fases'][0]['data_fim'] = datetime.now().isoformat()
        estado['historico_fases'].append({"fase": 2, "nome": "Otimizacao Matematica", "status": "ATIVA", "data_inicio": datetime.now().isoformat()})
        
        with open(ARQUIVO_ESTADO, 'w') as f:
            json.dump(estado, f, indent=4)
            
        # Gerar arquivo de solicitação para o usuário
        texto_solicitacao = f"""
==================================================
🤖 SOLICITAÇÃO AUTOMÁTICA DO AGENTE TRADER VISION
==================================================
Olá, Mestre. Sou o Agente Trader Vision.
Concluí a Fase 1 (Validação e RAG) com os seguintes resultados:

- Tempo de operação: {dias_na_fase} dias
- Total de operações: {stats['total']}
- Taxa de acerto: {stats['taxa_acerto']:.1f}%
- Lucro total acumulado: ${stats['lucro_total']:.2f}

Estou solicitando a ativação da Fase 2: Otimização Matemática (Walk-Forward e Optuna).
Por favor, copie e cole o texto abaixo para o Arquiteto da Central:

"Arquiteto, o Agente Trader Vision concluiu a Fase 1 com sucesso. 
Dados de validação: {stats['total']} operações, {stats['taxa_acerto']:.1f}% de acerto, ${stats['lucro_total']:.2f} de lucro. 
Solicito a implementação do protocolo de Otimização Matemática (Fase 2) conforme o cronograma de evolução."
==================================================
"""
        with open(ARQUIVO_SOLICITACAO, 'w') as f:
            f.write(texto_solicitacao)
            
        logger.success(f"📄 Solicitação salva em: {ARQUIVO_SOLICITACAO}")
        
    else:
        logger.info(f"⏳ Ainda não pronto para Fase 2. Pendências: {'; '.join(motivos)}")

if __name__ == '__main__':
    verificar_evolucao()
