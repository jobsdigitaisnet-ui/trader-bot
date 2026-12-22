import requests, pandas as pd, pandas_ta as ta, os, time, json, sys
from datetime import datetime
from loguru import logger
from dotenv import load_dotenv
import ccxt

# === MÓDULOS V8 + V9 ===
from modulos_avancados.stat_arb import StatisticalArbitrage
from modulos_avancados.hmm_regime import HMMRegimeDetector
from modulos_avancados.nlp_sentiment import NLPSentiment
from modulos_avancados.dl_patterns import DLPatternRecognition
from modulos_avancados.alpha_factors import AlphaFactorMining
from modulos_avancados.multi_strategy import MultiStrategyPortfolio
from modulos_avancados.liquidity_sweep import LiquiditySweepDetector
from modulos_avancados.hybrid_strategy import HybridStrategyEngine
from modulos_avancados.smart_dca import SmartDCA
from modulos_avancados.order_book_imbalance import OrderBookImbalance
from modulos_avancados.volatility_sizing import VolatilitySizing
from modulos_avancados.correlation_filter import CorrelationFilter
from modulos_avancados.enhanced_trailing_stop import EnhancedTrailingStop
from modulos_avancados.consecutive_loss import ConsecutiveLossProtection
from modulos_avancados.telegram_notifier import TelegramNotifier

# === 🛡️ AUTO-HEALER (NOVO) ===
from modulos_avancados.auto_healer import (
    api_fallback, heartbeat, persistence, autofix, with_retry
)

print("🔍 DEBUG: Inicializando Trader V9 com Auto-Cura...", flush=True)
load_dotenv('/home/userland/central_digital/config/.env')

logger.remove()
logger.add(sys.stdout, level="INFO")
logger.add('/home/userland/central_digital/logs/trader_v9.log', rotation='1 day', retention='30 days', level="INFO")

MERCADO_ATIVO = os.getenv('MERCADO_ATIVO', 'cripto')
DRY_RUN = os.getenv('DRY_RUN', 'True').lower() == 'true'
USE_TESTNET = os.getenv('USE_TESTNET', 'False').lower() == 'true'

PARES_ATIVOS = ['BTC-USDT', 'ETH-USDT', 'SOL-USDT', 'BNB-USDT', 'XRP-USDT', 'ADA-USDT']

exchange = ccxt.okx({
    'apiKey': os.getenv('EXCHANGE_API_KEY'),
    'secret': os.getenv('EXCHANGE_API_SECRET'),
    'password': os.getenv('EXCHANGE_API_PASSPHRASE'),
    'sandbox': True
})

# === INICIALIZAÇÃO DOS MÓDULOS ===
stat_arb = StatisticalArbitrage()
hmm_regime = HMMRegimeDetector()
nlp_sentiment = NLPSentiment()
dl_patterns = DLPatternRecognition()
alpha_factors = AlphaFactorMining()
liquidity_sweep = LiquiditySweepDetector()
hybrid_strategy = HybridStrategyEngine()
multi_strategy = MultiStrategyPortfolio()
dca_bot = SmartDCA(max_dca_levels=3, drop_trigger_pct=0.02, size_multiplier=1.5)
order_book = OrderBookImbalance()
volatility_sizing = VolatilitySizing()
correlation_filter = CorrelationFilter()
enhanced_trailing = EnhancedTrailingStop()
consecutive_loss = ConsecutiveLossProtection(risco_base=0.01)
notifier = TelegramNotifier()

# === 💾 RECUPERA POSIÇÕES SALVAS (se robô reiniciou) ===
posicoes_abertas = persistence.carregar()
if posicoes_abertas:
    logger.success(f"🔄 RECUPERADO: {len(posicoes_abertas)} posições restauradas do último estado")

def get_candles(timeframe='1h', limit=50, symbol='BTC-USDT'):
    """🛡️ Usa APIFallback: se Binance cair, tenta OKX, depois Bybit"""
    data, source = api_fallback.get_candles(symbol, timeframe, limit)
    if data:
        logger.info(f"   📡 Dados de {symbol} obtidos via {source.upper()}")
    return data

@with_retry(max_attempts=3, backoff_factor=2)
def safe_analyze(func, *args, **kwargs):
    """Wrapper seguro para análises - se um módulo falhar, não derruba o ciclo"""
    return func(*args, **kwargs)

def executar_operacao(direcao, symbol, preco, stop_loss, tamanho, motivo):
    global posicoes_abertas
    logger.info(f"🎯 EXECUTANDO: {direcao} {tamanho:.6f} {symbol} @ {preco:.2f}")
    
    if DRY_RUN:
        posicoes_abertas[symbol] = {'direcao': direcao, 'preco_entrada': preco, 'stop_loss': stop_loss, 'tamanho': tamanho, 'dca_count': 0, 'ultimo_preco': preco, 'hora': datetime.now().strftime("%H:%M")}
        persistence.salvar(posicoes_abertas)
        notifier.notificar_operacao(direcao, symbol, preco, tamanho, f"{motivo} (DRY RUN)")
        return True
    
    try:
        order = exchange.create_order(symbol, 'market', direcao.lower(), tamanho)
        if order:
            posicoes_abertas[symbol] = {'direcao': direcao, 'preco_entrada': preco, 'stop_loss': stop_loss, 'tamanho': tamanho, 'dca_count': 0, 'ultimo_preco': preco, 'hora': datetime.now().strftime("%H:%M")}
            enhanced_trailing.registrar_posicao(symbol, preco, direcao, get_candles('1h', 20, symbol) or [])
            persistence.salvar(posicoes_abertas)
            logger.success(f"✅ Ordem executada: {direcao} {tamanho:.6f} {symbol}")
            notifier.notificar_operacao(direcao, symbol, preco, tamanho, motivo)
            return True
    except Exception as e:
        logger.error(f"Erro ao executar ordem em {symbol}: {e}")
        if autofix.attempt_fix(e, 'executar_operacao'):
            logger.info("🔧 Auto-fix aplicado. Tentando novamente...")
    return False

def verificar_posicoes_abertas(symbol, preco_atual, candles_1h):
    global posicoes_abertas
    if symbol not in posicoes_abertas:
        return
    pos = posicoes_abertas[symbol]
    
    if pos['direcao'] == 'COMPRA':
        dca_op = dca_bot.verificar_oportunidade(pos, preco_atual)
        if dca_op:
            logger.info(f"🔄 DCA em {symbol}: +{dca_op['tamanho_compra']:.6f} @ {preco_atual:.2f}")
            if executar_operacao('COMPRA', symbol, preco_atual, pos['stop_loss'], dca_op['tamanho_compra'], 'DCA'):
                pos['preco_entrada'] = dca_op['novo_preco_medio']
                pos['tamanho'] = dca_op['novo_tamanho_total']
                pos['dca_count'] = dca_op['novo_dca_count']
                pos['ultimo_preco'] = preco_atual
                persistence.salvar(posicoes_abertas)
                notifier.notificar_dca(symbol, preco_atual, dca_op['novo_preco_medio'], dca_op['novo_dca_count'])
            return

    novo_stop = enhanced_trailing.atualizar_stop(symbol, preco_atual, candles_1h)
    if novo_stop and pos['direcao'] == 'COMPRA':
        pos['stop_loss'] = novo_stop
        persistence.salvar(posicoes_abertas)

    if pos['direcao'] == 'COMPRA' and preco_atual <= pos['stop_loss']:
        logger.warning(f"🛑 STOP LOSS em {symbol} @ {preco_atual:.2f}")
        lucro = (preco_atual - pos['preco_entrada']) * pos['tamanho']
        consecutive_loss.registrar_resultado(foi_lucro=(lucro > 0))
        notifier.notificar_stop_loss(symbol, pos['preco_entrada'], preco_atual, lucro)
        enhanced_trailing.remover_posicao(symbol)
        del posicoes_abertas[symbol]
        persistence.salvar(posicoes_abertas)

def analisar_par(symbol):
    logger.info(f"\n🔍 Analisando {symbol}...")
    candles_1h = get_candles('1h', 50, symbol)
    if not candles_1h:
        logger.warning(f'⚠️ Falha ao coletar candles de {symbol}. Pulando...')
        return None
    
    preco_atual = candles_1h[-1]['close']
    logger.info(f"💰 Preço {symbol}: ${preco_atual:.2f}")

    # === 🛡️ CADA ANÁLISE É PROTEGIDA (se uma falhar, as outras continuam) ===
    score_arb = 0.0
    score_sentiment = 0.0
    score_patterns = 0.0
    score_alpha = 0.0
    score_hybrid = 0.0
    score_ob = 0.0
    regime = 'NEUTRO'
    multiplicador_regime = 1.0
    
    try:
        regime, multiplicador_regime, motivo_regime, _ = hmm_regime.analisar_ativo(symbol)
        logger.info(f"🌊 Regime {symbol}: {regime}")
    except Exception as e:
        logger.warning(f"⚠️ HMM falhou: {e}")
    
    try:
        score_nlp_bruto, class_nlp, _ = nlp_sentiment.analisar_noticias_crypto(symbol.split('-')[0])
        score_sentiment = (score_nlp_bruto / 100) * 2.0
        logger.info(f"📰 Sentimento {symbol}: {class_nlp}")
    except Exception as e:
        logger.warning(f"⚠️ NLP falhou: {e}")
    
    try:
        score_patterns, padroes, _ = dl_patterns.analisar_ativo(symbol)
        if padroes and padroes[0] != 'Erro na busca de dados':
            logger.info(f"📊 Padrões {symbol}: {', '.join(padroes)}")
    except Exception as e:
        logger.warning(f"⚠️ Patterns falhou: {e}")
    
    try:
        score_alpha, _, _ = alpha_factors.analisar_ativo(symbol)
        logger.info(f"🧬 Alpha {symbol}: {score_alpha:+.2f}")
    except Exception as e:
        logger.warning(f"⚠️ Alpha falhou: {e}")
    
    try:
        score_hybrid, motivo_hybrid, _ = hybrid_strategy.analisar_ativo(symbol, regime_atual=regime)
        logger.info(f"⚙️ Hybrid {symbol}: {score_hybrid:+.2f}")
    except Exception as e:
        logger.warning(f"⚠️ Hybrid falhou: {e}")
    
    try:
        ob_imb, ob_class, ob_motivo = order_book.analisar_order_book(symbol)
        score_ob = ob_imb * 2.0
        logger.info(f"📚 Order Book {symbol}: {ob_class}")
    except Exception as e:
        logger.warning(f"⚠️ Order Book falhou: {e}")

    sinais = {'stat_arb': score_arb, 'regime': 0.0, 'sentiment': score_sentiment, 
              'patterns': score_patterns, 'alpha': score_alpha, 'hybrid': score_hybrid}
    score_final, detalhes = multi_strategy.calcular_score_final(sinais)
    score_final += score_ob * 0.10
    
    logger.info(f"🎯 SCORE FINAL {symbol}: {score_final:+.2f}")

    tamanho_base = 0.001
    try:
        vol_mult, vol_class, _ = volatility_sizing.calcular_multiplicador(symbol)
    except:
        vol_mult = 1.0
    try:
        corr, corr_mult, corr_class, _ = correlation_filter.calcular_correlacao(symbol, 'BTC-USDT')
    except:
        corr_mult = 1.0
    
    loss_mult, _ = consecutive_loss.get_multiplicador_risco()
    tamanho_final = tamanho_base * multiplicador_regime * vol_mult * corr_mult * loss_mult
    logger.info(f"💰 Tamanho {symbol}: {tamanho_final:.6f}")

    return {'symbol': symbol, 'preco': preco_atual, 'score': score_final, 
            'tamanho': tamanho_final, 'regime': regime, 'multiplicador': multiplicador_regime}

def rodar_agente():
    print("🔍 DEBUG: Iniciando loop principal com Auto-Cura...", flush=True)
    
    notifier.enviar_mensagem(
        "🛡️ <b>TRADER V9 INICIADO COM AUTO-CURA</b>\n\n"
        "✅ 13 Módulos de análise\n"
        "✅ Motor de Auto-Recuperação ativo\n"
        "✅ Watchdog externo monitorando\n"
        "✅ Persistência de posições ativa\n"
        "✅ Fallback de APIs (Binance/OKX/Bybit)\n"
        f"💱 {len(PARES_ATIVOS)} pares monitorados\n"
        f"⏰ {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}",
        "🛡️"
    )

    logger.info('=' * 70)
    logger.info('🚀 TRADER V9 MULTI-PARES + AUTO-HEALING')
    logger.info('=' * 70)

    ciclo = 0
    while True:
        try:
            ciclo += 1
            heartbeat.pulse()  # 🛡️ Escreve pulso para o Watchdog
            
            logger.info(f"\n{'='*70}")
            logger.info(f"📡 CICLO #{ciclo}: {datetime.now().strftime('%d/%m %H:%M:%S')}")
            logger.info(f"{'='*70}")
            
            resultados = []
            for i, par in enumerate(PARES_ATIVOS):
                logger.info(f"\n[{i+1}/{len(PARES_ATIVOS)}] Processando {par}...")
                try:
                    resultado = analisar_par(par)
                    if resultado:
                        resultados.append(resultado)
                except Exception as e:
                    logger.error(f"❌ Erro ao analisar {par}: {e}")
                    if not autofix.attempt_fix(e, f'analise_{par}'):
                        logger.warning(f"⚠️ Pulando {par} neste ciclo")
                
                if i < len(PARES_ATIVOS) - 1:
                    time.sleep(2)
            
            heartbeat.pulse()
            
            logger.info(f"\n{'='*70}")
            logger.info(f"🎯 TOMADA DE DECISÃO - CICLO #{ciclo}")
            logger.info(f"{'='*70}")
            
            for res in resultados:
                symbol, score, preco, tamanho = res['symbol'], res['score'], res['preco'], res['tamanho']
                try:
                    if score >= 1.5:
                        executar_operacao('COMPRA', symbol, preco, preco * 0.98, tamanho, f"Score {score:+.2f}")
                    elif score <= -1.5:
                        executar_operacao('VENDA', symbol, preco, preco * 1.02, tamanho, f"Score {score:+.2f}")
                    else:
                        logger.info(f"⏸️ {symbol}: Sem confluência (Score: {score:+.2f})")
                except Exception as e:
                    logger.error(f"❌ Erro na decisão {symbol}: {e}")
            
            for symbol in list(posicoes_abertas.keys()):
                try:
                    candles = get_candles('1h', 20, symbol)
                    if candles:
                        verificar_posicoes_abertas(symbol, candles[-1]['close'], candles)
                except Exception as e:
                    logger.error(f"Erro ao verificar {symbol}: {e}")
            
            heartbeat.pulse()
            persistence.salvar(posicoes_abertas)
            
            logger.info(f"\n✅ Ciclo #{ciclo} completo. Aguardando 1 hora...")
            logger.info(f"{'='*70}\n")
            time.sleep(3600)

        except KeyboardInterrupt:
            logger.info('Agente parado pelo usuário')
            notifier.enviar_mensagem("⏸️ <b>TRADER V9 PARADO</b>\n\nInterrompido manualmente.", "⏸️")
            break
        except Exception as e:
            logger.error(f'🚨 Erro no loop principal: {e}')
            if autofix.attempt_fix(e, 'loop_principal'):
                logger.info("🔧 Auto-fix aplicado. Retomando...")
                time.sleep(30)
            else:
                notifier.notificar_alerta_critico("ERRO NÃO-RECUPERÁVEL", f"Erro: {str(e)[:200]}\n\nO Watchdog vai reiniciar automaticamente.")
                raise  # Deixa o Watchdog reiniciar
            time.sleep(60)

if __name__ == '__main__':
    rodar_agente()
