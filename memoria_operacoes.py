import json
import os
from datetime import datetime
from loguru import logger

ARQUIVO_MEMORIA = "/home/userland/central_digital/logs/memoria_operacoes.json"

class MemoriaOperacoes:
    def __init__(self):
        os.makedirs(os.path.dirname(ARQUIVO_MEMORIA), exist_ok=True)
        self.operacoes = self._carregar()
        
    def _carregar(self):
        if os.path.exists(ARQUIVO_MEMORIA):
            with open(ARQUIVO_MEMORIA, 'r') as f:
                return json.load(f)
        return []
    
    def _salvar(self):
        with open(ARQUIVO_MEMORIA, 'w') as f:
            json.dump(self.operacoes, f, indent=2)
    
    def registrar_operacao(self, simbolo, direcao, preco_entrada, stop_loss, take_profit, sinais, regime, resultado=None, lucro=None):
        operacao = {
            "id": len(self.operacoes) + 1,
            "timestamp": datetime.now().isoformat(),
            "simbolo": simbolo, "direcao": direcao, "preco_entrada": preco_entrada,
            "stop_loss": stop_loss, "take_profit": take_profit, "sinais": sinais,
            "regime": regime, "resultado": resultado, "lucro": lucro
        }
        self.operacoes.append(operacao)
        self._salvar()
        logger.info(f"Operacao #{operacao['id']} registrada: {direcao} {simbolo}")
        return operacao['id']
    
    def estatisticas(self):
        fechadas = [o for o in self.operacoes if o.get('resultado') in ['sucesso', 'fracasso']]
        if not fechadas:
            return {"total": 0, "taxa_acerto": 0, "lucro_total": 0}
        sucessos = sum(1 for o in fechadas if o.get('resultado') == 'sucesso')
        lucro_total = sum(o.get('lucro', 0) for o in fechadas)
        return {
            "total": len(fechadas), "sucessos": sucessos, "fracassos": len(fechadas) - sucessos,
            "taxa_acerto": (sucessos / len(fechadas) * 100), "lucro_total": lucro_total
        }
