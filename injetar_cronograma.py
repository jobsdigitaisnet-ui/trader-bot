import json
import os
from datetime import datetime
from loguru import logger
from enciclopedia_trading import EnciclopediaTrading

# 1. Criar o arquivo de Estado de Evolução
ESTADO_FILE = "/home/userland/central_digital/trader/estado_evolucao.json"

estado_inicial = {
    "fase_atual": 1,
    "data_inicio": datetime.now().isoformat(),
    "historico_fases": [
        {"fase": 1, "nome": "Validacao e RAG", "status": "ATIVA", "data_inicio": datetime.now().isoformat()}
    ],
    "proxima_transicao": "2027-01-15",
    "requisitos_fase_atual": [
        "Rodar 30 dias em Paper Trading",
        "Acumular 50 operações na memória dinâmica",
        "Validar taxa de acerto histórica > 55%"
    ]
}

with open(ESTADO_FILE, 'w') as f:
    json.dump(estado_inicial, f, indent=4)

logger.info("📁 Estado de evolução salvo em estado_evolucao.json")

# 2. Injetar o Cronograma na Enciclopédia (Memória de Longo Prazo)
enciclopedia = EnciclopediaTrading()

roadmap = [
    {
        "titulo": "Fase 1: Validacao e RAG (Mes 1)",
        "descricao": "Foco em paper trading, confluencia de indicadores e alimentacao da enciclopedia com erros e acertos reais. O agente aprende a filtrar ruido de mercado.",
        "categoria": "cronograma_evolucao",
        "resultado": "sucesso"
    },
    {
        "titulo": "Fase 2: Otimizacao Matematica (Mes 2-3)",
        "descricao": "Ativacao do Walk-Forward Optimization e Optuna. O agente testa milhares de combinacoes de parametros para evitar overfitting e encontrar a configuracao matematica ideal.",
        "categoria": "cronograma_evolucao",
        "resultado": "sucesso"
    },
    {
        "titulo": "Fase 3: Machine Learning e Sentimento (Mes 4-6)",
        "descricao": "Integracao de modelos XGBoost/LightGBM para prever probabilidades. Adicao de APIs de sentimento (noticias, medo/ganancia) para filtrar eventos macroeconomicos.",
        "categoria": "cronograma_evolucao",
        "resultado": "sucesso"
    },
    {
        "titulo": "Fase 4: Aprendizado por Reforco e Escala (Mes 7+)",
        "descricao": "O agente passa a usar Reinforcement Learning (PPO/DQN) para aprender com o ambiente em tempo real. Migracao de UserLAnd para servidor Cloud (AWS/DigitalOcean) para operacao 24/7.",
        "categoria": "cronograma_evolucao",
        "resultado": "sucesso"
    }
]

for item in roadmap:
    enciclopedia.adicionar_conhecimento(
        titulo=item["titulo"],
        descricao=item["descricao"],
        categoria=item["categoria"],
        resultado=item["resultado"]
    )

logger.info("🧠 Cronograma de Evolucao injetado na memoria do agente!")

# 3. Mensagem do Agente
print("\n" + "="*50)
print("🤖 MENSAGEM DO AGENTE TRADER VISION:")
print("="*50)
print("Fase atual: 1 (Validacao e RAG)")
print("Objetivo: Coletar dados e aprender com o mercado.")
print("Proxima atualizacao prevista: 15/01/2027")
print("Aguardando 30 dias de operacoes para solicitar Fase 2.")
print("="*50 + "\n")

