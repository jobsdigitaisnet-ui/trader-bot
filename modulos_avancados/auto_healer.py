import time, functools, json, os, requests
from datetime import datetime
from loguru import logger

# ============================================
# CAMADA 2: AUTO-HEALER INTERNO
# ============================================

class CircuitBreaker:
    """Se uma API falhar 3x seguidas, 'desliga' ela por 5 min (evita travar o robô)"""
    def __init__(self, name, failure_threshold=3, recovery_time=300):
        self.name = name
        self.failure_threshold = failure_threshold
        self.recovery_time = recovery_time
        self.failures = 0
        self.last_failure_time = 0
        self.state = "CLOSED"  # CLOSED = funcionando, OPEN = desligado
    
    def can_proceed(self):
        if self.state == "OPEN":
            if time.time() - self.last_failure_time > self.recovery_time:
                self.state = "HALF_OPEN"
                logger.info(f"🔄 Circuit Breaker {self.name}: tentando recuperação...")
                return True
            return False
        return True
    
    def record_success(self):
        self.failures = 0
        if self.state != "CLOSED":
            logger.success(f"✅ Circuit Breaker {self.name}: recuperado!")
        self.state = "CLOSED"
    
    def record_failure(self):
        self.failures += 1
        self.last_failure_time = time.time()
        if self.failures >= self.failure_threshold:
            self.state = "OPEN"
            logger.warning(f"⛔ Circuit Breaker {self.name}: DESLIGADO por 5min (falhas repetidas)")


def with_retry(max_attempts=3, backoff_factor=2, exceptions=(Exception,)):
    """Decorator: se falhar, tenta de novo com espera crescente (1s, 2s, 4s)"""
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            last_error = None
            for attempt in range(1, max_attempts + 1):
                try:
                    result = func(*args, **kwargs)
                    if attempt > 1:
                        logger.info(f"🔧 {func.__name__}: recuperado na tentativa {attempt}")
                    return result
                except exceptions as e:
                    last_error = e
                    wait = backoff_factor ** (attempt - 1)
                    logger.warning(f"⚠️ {func.__name__} falhou (tentativa {attempt}/{max_attempts}): {e}")
                    if attempt < max_attempts:
                        logger.info(f"   ⏳ Aguardando {wait}s antes de tentar de novo...")
                        time.sleep(wait)
            logger.error(f"❌ {func.__name__}: FALHOU após {max_attempts} tentativas")
            raise last_error
        return wrapper
    return decorator


class APIFallback:
    """Se Binance cair, tenta OKX. Se OKX cair, tenta Bybit. Nunca trava."""
    
    SOURCES = [
        ('binance', 'https://api.binance.com'),
        ('okx', 'https://www.okx.com'),
        ('bybit', 'https://api.bybit.com')
    ]
    
    def __init__(self):
        self.breakers = {name: CircuitBreaker(name) for name, _ in self.SOURCES}
        self.primary = 'binance'
    
    def get_candles(self, symbol, interval='1h', limit=50):
        sym = symbol.replace("-", "")
        
        # Tenta primeiro o primário
        for source_name, base_url in self.SOURCES:
            breaker = self.breakers[source_name]
            if not breaker.can_proceed():
                logger.info(f"⏭️ {source_name}: pulando (circuit breaker aberto)")
                continue
            
            try:
                if source_name == 'binance':
                    url = f'{base_url}/api/v3/klines?symbol={sym}&interval={interval}&limit={limit}'
                    r = requests.get(url, timeout=10)
                    r.raise_for_status()
                    data = [{'open': float(c[1]), 'high': float(c[2]), 'low': float(c[3]), 
                             'close': float(c[4]), 'volume': float(c[5])} for c in r.json()]
                elif source_name == 'okx':
                    url = f'{base_url}/api/v5/market/candles?instId={symbol}&bar={interval}&limit={limit}'
                    r = requests.get(url, timeout=10)
                    r.raise_for_status()
                    js = r.json().get('data', [])
                    data = [{'open': float(c[1]), 'high': float(c[2]), 'low': float(c[3]),
                             'close': float(c[4]), 'volume': float(c[5])} for c in reversed(js)]
                elif source_name == 'bybit':
                    url = f'{base_url}/v5/market/kline?category=spot&symbol={sym}&interval=60&limit={limit}'
                    r = requests.get(url, timeout=10)
                    r.raise_for_status()
                    js = r.json().get('result', {}).get('list', [])
                    data = [{'open': float(c[1]), 'high': float(c[2]), 'low': float(c[3]),
                             'close': float(c[4]), 'volume': float(c[5])} for c in reversed(js)]
                
                breaker.record_success()
                if source_name != self.primary:
                    logger.warning(f"🔄 FALLBACK ATIVADO: usando {source_name} (primário {self.primary} indisponível)")
                return data, source_name
                
            except Exception as e:
                breaker.record_failure()
                logger.warning(f"❌ {source_name} falhou: {e}")
                continue
        
        logger.error("🚨 TODAS as APIs falharam! Aguardando 30s...")
        time.sleep(30)
        return None, None


class Heartbeat:
    """Escreve um arquivo de 'pulso' a cada ciclo. Watchdog usa isso para detectar zumbis."""
    def __init__(self, path='/tmp/trader_v9_heartbeat'):
        self.path = path
    
    def pulse(self):
        with open(self.path, 'w') as f:
            f.write(str(time.time()))
    
    def is_alive(self, max_age=600):  # 10 min de tolerância
        try:
            with open(self.path, 'r') as f:
                last = float(f.read())
            return (time.time() - last) < max_age
        except:
            return False


class PositionPersistence:
    """Salva posições em JSON. Se o robô reiniciar, recupera tudo (não perde nada)."""
    def __init__(self, path='/home/userland/central_digital/data/posicoes.json'):
        self.path = path
        os.makedirs(os.path.dirname(path), exist_ok=True)
    
    def salvar(self, posicoes):
        try:
            with open(self.path, 'w') as f:
                json.dump({
                    'posicoes': posicoes,
                    'timestamp': datetime.now().isoformat(),
                    'pid': os.getpid()
                }, f, indent=2)
        except Exception as e:
            logger.error(f"Erro ao salvar posições: {e}")
    
    def carregar(self):
        try:
            if os.path.exists(self.path):
                with open(self.path, 'r') as f:
                    data = json.load(f)
                pos = data.get('posicoes', {})
                if pos:
                    logger.success(f"💾 POSIÇÕES RECUPERADAS: {len(pos)} posições restauradas")
                return pos
            return {}
        except Exception as e:
            logger.error(f"Erro ao carregar posições: {e}")
            return {}


class AutoFixer:
    """Tenta corrigir erros comuns automaticamente"""
    
    @staticmethod
    def attempt_fix(error, context):
        error_str = str(error).lower()
        logger.warning(f"🔧 AUTO-FIX tentando resolver: {error_str[:80]}")
        
        # Erro de conexão
        if 'connection' in error_str or 'timeout' in error_str:
            logger.info("   → Fix: aguardando 10s para rede estabilizar...")
            time.sleep(10)
            return True
        
        # Rate limit (429)
        if '429' in error_str or 'rate limit' in error_str or 'too many requests' in error_str:
            logger.info("   → Fix: aguardando 60s (rate limit)...")
            time.sleep(60)
            return True
        
        # Erro de módulo
        if 'modulenotfound' in error_str or 'importerror' in error_str:
            logger.info("   → Fix: limpando cache de imports...")
            import sys
            for mod in list(sys.modules.keys()):
                if 'modulos_avancados' in mod:
                    del sys.modules[mod]
            return True
        
        # Erro de memória
        if 'memoryerror' in error_str or 'cannot allocate' in error_str:
            logger.info("   → Fix: limpando memória...")
            import gc
            gc.collect()
            return True
        
        return False  # Não sabe corrigir


# Instâncias globais prontas para uso
api_fallback = APIFallback()
heartbeat = Heartbeat()
persistence = PositionPersistence()
autofix = AutoFixer()

logger.info("🛡️ Auto-Healer Engine carregado com sucesso!")
