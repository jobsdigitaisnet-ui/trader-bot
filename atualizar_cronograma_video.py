import json
from datetime import datetime
from loguru import logger
from enciclopedia_trading import EnciclopediaTrading

ARQUIVO_ESTADO = "/home/userland/central_digital/trader/estado_evolucao.json"

# 1. Atualizar estado de evolução
with open(ARQUIVO_ESTADO, 'r') as f:
    estado = json.load(f)

estado['marcos_tecnicos'] = {
    "video_celular": {"limite": "3-5 minutos", "resolucao": "1080p", "status": "ATIVO"},
    "video_nuvem": {"limite": "Ilimitado", "resolucao": "4K", "status": "Fase 4 (Mês 7+)"},
    "motivo": "RAM do Android limita renderização de muitas cenas em alta resolução"
}

estado['historico_fases'][0]['marco_video'] = "Limite 3-5 min no celular - migrar para nuvem na Fase 4"

with open(ARQUIVO_ESTADO, 'w') as f:
    json.dump(estado, f, indent=4, ensure_ascii=False)

# 2. Injetar na enciclopédia
enc = EnciclopediaTrading()
enc.adicionar_conhecimento(
    "Marco Técnico: Limite de Vídeo no Celular",
    "UserLAnd no Android tem limite de RAM. Vídeos de 1080p travam após 3-5 minutos. Solução: reduzir para 720p ou migrar renderização para nuvem (Fase 4).",
    "marco_tecnico",
    "sucesso"
)

enc.adicionar_conhecimento(
    "Marco Técnico: Vídeo Ilimitado na Nuvem",
    "Na Fase 4, migrar para servidor cloud (AWS/DigitalOcean). Permite vídeos de 30-60 minutos em 4K sem limitações de hardware local.",
    "marco_tecnico",
    "sucesso"
)

logger.info("✅ Cronograma de vídeo atualizado")
print("\n📊 MARCOS TÉCNICOS REGISTRADOS:")
print("• Fase 1-3: Vídeos de 3-5 min (1080p) no celular")
print("• Fase 4+: Vídeos ilimitados (4K) na nuvem")
print("• Regra: Não pular etapas - evoluir com prudência")

