import ccxt
import os
from dotenv import load_dotenv
from loguru import logger
from memoria_operacoes import MemoriaOperacoes

load_dotenv('/home/userland/central_digital/config/.env')

DRY_RUN = os.getenv('DRY_RUN', 'True').lower() == 'true'
USE_TESTNET = os.getenv('USE_TESTNET', 'False').lower() == 'true'
API_KEY = os.getenv('EXCHANGE_API_KEY', '')
API_SECRET = os.getenv('EXCHANGE_API_SECRET', '')
API_PASSPHRASE = os.getenv('EXCHANGE_API_PASSPHRASE', '')

memoria = MemoriaOperacoes()

class ExecutorOrdens:
    def __init__(self):
        try:
            config = {
                'apiKey': API_KEY,
                'secret': API_SECRET,
                'password': API_PASSPHRASE,
                'enableRateLimit': True,
                'options': {'defaultType': 'spot'}
            }
            
            if USE_TESTNET:
                config['sandbox'] = True
                logger.warning("🧪 MODO TESTNET: Operando na conta DEMO da OKX (dinheiro fictício)")
            elif DRY_RUN:
                logger.warning("🛑 MODO DRY_RUN: Ordens simuladas localmente")
            else:
                logger.success("✅ MODO LIVE: Ordens REAIS na OKX!")
            
            self.exchange = ccxt.okx(config)

        except Exception as e:
            logger.error(f"❌ Erro ao inicializar OKX: {e}")
            raise

    def calcular_tamanho_posicao(self, saldo_total, risco_por_trade, preco_entrada, stop_loss):
        risco_dolar = saldo_total * risco_por_trade
        distancia_stop = abs(preco_entrada - stop_loss)
        if distancia_stop == 0:
            return 0
        return risco_dolar / distancia_stop

    def testar_conexao(self):
        try:
            if DRY_RUN and not USE_TESTNET:
                logger.info("🧪 [DRY_RUN] Teste simulado")
                return True
            
            saldo = self.exchange.fetch_balance()
            usdt = saldo.get('USDT', {}).get('free', 0)
            usdc = saldo.get('USDC', {}).get('free', 0)
            logger.success(f"✅ Conexão OKX OK! Saldo USDT: {usdt} | USDC: {usdc}")
            return True
        except Exception as e:
            logger.error(f"❌ Falha conexão OKX: {e}")
            return False

    def enviar_ordem(self, symbol, side, amount, price=None):
        try:
            if DRY_RUN and not USE_TESTNET:
                logger.info(f"🧪 [DRY_RUN] Ordem simulada: {side} {amount} {symbol}")
                return {'id': 'simulado', 'status': 'simulado'}
            
            order = self.exchange.create_order(symbol, 'limit', side, amount, price)
            logger.success(f"✅ Ordem enviada: {side} {amount} {symbol} @ {price}")
            return order
        except Exception as e:
            logger.error(f"❌ Erro ao enviar ordem: {e}")
            return None
