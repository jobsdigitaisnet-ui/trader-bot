import sys
print("🔍 DEBUG: Iniciando...", flush=True)

try:
    print("🔍 DEBUG: Importando os...", flush=True)
    import os
    print("✅ os OK", flush=True)
    
    print("🔍 DEBUG: Importando time...", flush=True)
    import time
    print("✅ time OK", flush=True)
    
    print("🔍 DEBUG: Importando requests...", flush=True)
    import requests
    print("✅ requests OK", flush=True)
    
    print("🔍 DEBUG: Importando loguru...", flush=True)
    from loguru import logger
    print("✅ loguru OK", flush=True)
    
    print("🔍 DEBUG: Importando dotenv...", flush=True)
    from dotenv import load_dotenv
    print("✅ dotenv OK", flush=True)
    
    print("🔍 DEBUG: Importando ccxt...", flush=True)
    import ccxt
    print("✅ ccxt OK", flush=True)
    
    print("🔍 DEBUG: Carregando .env...", flush=True)
    load_dotenv('/home/userland/central_digital/config/.env')
    print("✅ .env OK", flush=True)
    
    print("🔍 DEBUG: Configurando logger...", flush=True)
    logger.add('/tmp/test.log')
    print("✅ logger OK", flush=True)
    
    print("🔍 DEBUG: Criando executor OKX...", flush=True)
    exchange = ccxt.okx({
        'apiKey': os.getenv('EXCHANGE_API_KEY'),
        'secret': os.getenv('EXCHANGE_API_SECRET'),
        'password': os.getenv('EXCHANGE_API_PASSPHRASE'),
        'sandbox': True
    })
    print("✅ exchange OK", flush=True)
    
    print("🔍 DEBUG: Testando conexão...", flush=True)
    balance = exchange.fetch_balance()
    print(f"✅ Conexão OK! Saldo: {balance.get('USDT', {}).get('free', 0)}", flush=True)
    
    print("🔍 DEBUG: Importando módulos V8...", flush=True)
    from modulos_avancados.smart_dca import SmartDCA
    print("✅ SmartDCA OK", flush=True)
    
    print("🔍 DEBUG: Importando stat_arb...", flush=True)
    from modulos_avancados.stat_arb import StatisticalArbitrage
    print("✅ stat_arb OK", flush=True)
    
    print("\n✅✅✅ TODOS OS MÓDULOS CARREGARAM COM SUCESSO! ✅✅✅", flush=True)
    
except Exception as e:
    print(f"\n❌❌❌ ERRO: {e}", flush=True)
    import traceback
    traceback.print_exc()
