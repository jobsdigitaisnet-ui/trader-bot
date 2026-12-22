import requests
import os
from loguru import logger

class TelegramNotifier:
    """Envia notificações do Trader V9 para o Telegram"""
    
    def __init__(self):
        self.token = os.getenv('TG_BOT_TOKEN')
        self.chat_id = os.getenv('TG_ALLOWED_CHAT_ID')
        self.base_url = f"https://api.telegram.org/bot{self.token}"
        self.ativo = bool(self.token and self.chat_id)
        
        if not self.ativo:
            logger.warning("⚠️ Telegram não configurado. Verifique TG_BOT_TOKEN e TG_ALLOWED_CHAT_ID no .env")
    
    def enviar_mensagem(self, texto, emoji="📊"):
        """Envia mensagem formatada para o Telegram"""
        if not self.ativo:
            return False
        
        mensagem_completa = f"{emoji} {texto}"
        
        try:
            url = f"{self.base_url}/sendMessage"
            payload = {
                'chat_id': self.chat_id,
                'text': mensagem_completa,
                'parse_mode': 'HTML'
            }
            r = requests.post(url, json=payload, timeout=10)
            if r.status_code == 200:
                logger.info(f"📤 Notificação enviada ao Telegram")
                return True
            else:
                logger.warning(f"⚠️ Falha ao enviar: {r.text}")
                return False
        except Exception as e:
            logger.error(f"❌ Erro no Telegram: {e}")
            return False
    
    def notificar_operacao(self, direcao, symbol, preco, tamanho, motivo):
        """Notifica nova operação"""
        emoji = "🟢" if direcao == "COMPRA" else "🔴"
        texto = f"""<b>{emoji} NOVA OPERAÇÃO {direcao}</b>

💱 Par: {symbol}
💰 Preço: ${preco:.2f}
📦 Tamanho: {tamanho:.6f}
📝 Motivo: {motivo}
⏰ Hora: {__import__('datetime').datetime.now().strftime('%H:%M:%S')}"""
        return self.enviar_mensagem(texto, emoji)
    
    def notificar_dca(self, symbol, preco, novo_pm, nivel):
        """Notifica execução de DCA"""
        texto = f"""<b>🔄 DCA EXECUTADO</b>

💱 Par: {symbol}
💰 Preço de compra: ${preco:.2f}
📊 Novo Preço Médio: ${novo_pm:.2f}
🔢 Nível: {nivel}/3
✅ Operação de média ativada"""
        return self.enviar_mensagem(texto, "🔄")
    
    def notificar_stop_loss(self, symbol, preco_entrada, preco_saida, lucro):
        """Notifica stop loss acionado"""
        emoji = "💰" if lucro > 0 else "💸"
        texto = f"""<b>{emoji} STOP LOSS ACIONADO</b>

💱 Par: {symbol}
📥 Entrada: ${preco_entrada:.2f}
📤 Saída: ${preco_saida:.2f}
💵 Resultado: ${lucro:.2f} USDT
{'✅ Operação com lucro!' if lucro > 0 else '⚠️ Operação com prejuízo'}"""
        return self.enviar_mensagem(texto, emoji)
    
    def notificar_resumo_ciclo(self, ciclo, preco, score_final, decisao, detalhes_top):
        """Notifica resumo do ciclo de análise"""
        texto = f"""<b>📊 CICLO #{ciclo} CONCLUÍDO</b>

💰 BTC: ${preco:.2f}
🎯 Score Final: {score_final:+.2f}
📋 Decisão: {decisao}

<b>Top 3 Fatores:</b>
{detalhes_top}

⏰ {__import__('datetime').datetime.now().strftime('%H:%M:%S')}"""
        return self.enviar_mensagem(texto, "📊")
    
    def notificar_alerta_critico(self, titulo, mensagem):
        """Notifica alertas críticos (oportunidades raras, proteções)"""
        texto = f"""<b>🚨 ALERTA CRÍTICO</b>

<b>{titulo}</b>

{mensagem}

⏰ {__import__('datetime').datetime.now().strftime('%H:%M:%S')}"""
        return self.enviar_mensagem(texto, "🚨")
