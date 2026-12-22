import sys
sys.path.insert(0, '/home/userland/central_digital/trader')
from enciclopedia_trading import EnciclopediaTrading
from loguru import logger

def injetar_elite():
    enc = EnciclopediaTrading()
    
    # ============================================
    # JESSE LIVERMORE (1877-1940) - O Especulador
    # ============================================
    enc.adicionar_conhecimento("Livermore Pivotal Points", "Ponto pivotal: quando preco rompe resistencia apos consolidacao prolongada. Entrada no rompimento com volume alto. Stop abaixo do ponto pivotal. Alvo: projecao da amplitude da consolidacao. Taxa: 70%+ em tendencias fortes.", "livermore", "sucesso")
    enc.adicionar_conhecimento("Livermore Pyramid", "Piramidacao: adicionar posicao apenas quando trade esta no lucro. Nunca adicionar em posicao perdedora. Regra: adicionar 50% do tamanho original a cada 10% de movimento favoravel.", "livermore", "sucesso")
    enc.adicionar_conhecimento("Livermore Erro: Operar contra tendencia", "Nunca operar contra a tendencia principal. Se mercado esta em alta, so comprar. Se esta em baixa, so vender. Tentar adivinhar topos e fundos e erro fatal.", "livermore", "fracasso")
    
    # ============================================
    # GEORGE SOROS - Teoria da Reflexividade
    # ============================================
    enc.adicionar_conhecimento("Soros Reflexividade", "Mercados sao reflexivos: precos afetam fundamentos e vice-versa. Identificar bolhas quando narrativa e preco se alimentam mutuamente. Operar contra bolha quando momentum enfraquece.", "soros", "sucesso")
    enc.adicionar_conhecimento("Soros Assimetria de Risco", "Apostar grande quando risco/retorno e assimetrico. Exemplo: risco 1 para ganhar 10. Soros: 'Nao importa se voce acerta ou erra, mas quanto voce ganha quando acerta e quanto perde quando erra.'", "soros", "sucesso")
    enc.adicionar_conhecimento("Soros Erro: Ignorar macro", "Operar sem considerar contexto macroeconomico. Soros opera baseado em teses macro (politica monetaria, crises). Ignorar macro = operar cego.", "soros", "fracasso")
    
    # ============================================
    # STANLEY DRUCKENMILLER - Concentração
    # ============================================
    enc.adicionar_conhecimento("Druckenmiller Concentracao", "Concentrar posicoes quando tem alta conviccao. Druckenmiller: 'A chave para ganhar dinheiro e ter coragem de apostar grande quando voce esta certo.' Max 5-10 posicoes.", "druckenmiller", "sucesso")
    enc.adicionar_conhecimento("Druckenmiller Corte Rapido", "Cortar perdas rapidamente. Se trade vai contra voce, saia imediatamente. Nao espere. Druckenmiller perdeu $100M em um dia e aprendeu: corte e sagrado.", "druckenmiller", "sucesso")
    
    # ============================================
    # RAY DALIO - All Weather
    # ============================================
    enc.adicionar_conhecimento("Dalio All Weather", "Portfolio All Weather: 30% acoes, 40% titulos longo prazo, 15% titulos medio prazo, 7.5% ouro, 7.5% commodities. Balanceia risco entre inflacao/deflacao e crescimento/recessao.", "dalio", "sucesso")
    enc.adicionar_conhecimento("Dalio Diversificacao de Risco", "Diversificar por tipo de risco, nao por ativo. Ter 15+ posicoes nao correlacionadas reduz volatilidade sem sacrificar retorno.", "dalio", "sucesso")
    
    # ============================================
    # JIM SIMONS - Renaissance Technologies
    # ============================================
    enc.adicionar_conhecimento("Simons Mean Reversion", "Mean reversion estatistica: quando preco se desvia 2+ desvios padrao da media, apostar na reversao. Usar modelos matematicos, nao intuicao. Taxa de acerto: 50.75% (mas com milhares de trades).", "simons", "sucesso")
    enc.adicionar_conhecimento("Simons Dados Alternativos", "Usar dados alternativos: sentimento de noticias, dados de satélite, fluxo de ordens. Renaissance usa 100+ fontes de dados nao convencionais.", "simons", "sucesso")
    enc.adicionar_conhecimento("Simons Erro: Overfitting", "Overfitting em backtesting: modelo funciona no passado mas falha no futuro. Solucao: walk-forward optimization e out-of-sample testing.", "simons", "fracasso")
    
    # ============================================
    # LINDA RASCHKE - Holy Grail
    # ============================================
    enc.adicionar_conhecimento("Raschke Holy Grail Setup", "Holy Grail: pullback para media movel de 20 periodos em tendencia forte (ADX > 30). Entrada no candle de reversao apos pullback. Stop abaixo do pullback. Alvo: extensao de 1.5x ATR.", "raschke", "sucesso")
    enc.adicionar_conhecimento("Raschke Momentum", "Momentum: comprar quando RSI > 70 em tendencia de alta (contra-intuitivo). Vender quando RSI < 30 em tendencia de baixa. Momentum continua mais do que se espera.", "raschke", "sucesso")
    
    # ============================================
    # MARK MINERVINI - SEPA/VCP
    # ============================================
    enc.adicionar_conhecimento("Minervini VCP", "Volatility Contraction Pattern: preco consolida com volatilidade decrescente (3-5 contracoes). Entrada no rompimento da ultima contracao com volume alto. Stop: 5-8% abaixo.", "minervini", "sucesso")
    enc.adicionar_conhecimento("Minervini SEPA", "Specific Entry Point Analysis: 5 filtros - tendencia de alta, fundamento forte, catalisador, entrada precisa, saida definida. So operar quando todos os 5 estao presentes.", "minervini", "sucesso")
    
    # ============================================
    # NICOLAS DARVAS - Box Theory
    # ============================================
    enc.adicionar_conhecimento("Darvas Box Theory", "Box Theory: preco forma caixas (ranges). Comprar quando rompe topo da caixa com volume. Stop: fundo da caixa. Alvo: proxima caixa. Darvas transformou $10k em $2M nos anos 60.", "darvas", "sucesso")
    
    # ============================================
    # RICHARD DONCHIAN - Trend Following
    # ============================================
    enc.adicionar_conhecimento("Donchian 4/20 Week Rule", "Regra 4/20 semanas: comprar quando preco atinge maxima de 4 semanas. Vender quando atinge minima de 20 semanas. Sistema mecanico simples que captura tendencias longas.", "donchian", "sucesso")
    
    # ============================================
    # ED THORP - Kelly Criterion
    # ============================================
    enc.adicionar_conhecimento("Thorp Kelly Criterion", "Kelly Criterion: tamanho da posicao = (win_rate * reward - loss_rate) / reward. Exemplo: 60% win rate, 1:1 reward = 20% do capital. Nunca usar Kelly cheio, usar meio Kelly para seguranca.", "thorp", "sucesso")
    enc.adicionar_conhecimento("Thorp Arbitragem", "Arbitragem estatistica: explorar ineficiencias temporarias entre ativos correlacionados. Thorp fez 20% ao ano com arbitragem de warrants e acoes.", "thorp", "sucesso")
    
    # ============================================
    # BRUCE KOVNER - Macro Trading
    # ============================================
    enc.adicionar_conhecimento("Kovner Risk Management", "Kovner: nunca arriscar mais de 1% do capital em um trade. Se perdeu 3 trades seguidos, parar e revisar. Preservacao de capital e prioridade #1.", "kovner", "sucesso")
    
    # ============================================
    # JOHN PAULSON - Assimetria
    # ============================================
    enc.adicionar_conhecimento("Paulson Assimetria", "Buscar assimetria: risco limitado, ganho ilimitado. Paulson ganhou $4B no subprime porque risco era pequeno (premio de opcao) e ganho era enorme.", "paulson", "sucesso")
    
    # ============================================
    # DAVID TEPPER - Distressed
    # ============================================
    enc.adicionar_conhecimento("Tepper Distressed", "Comprar quando ha panico: 'Buy when there's blood in the streets.' Tepper ganhou $7B em 2009 comprando bancos durante crise. Requer coragem e analise fundamentalista.", "tepper", "sucesso")
    
    # ============================================
    # SISTEMAS DE EMPRESAS RENOMADAS
    # ============================================
    
    # Renaissance Technologies
    enc.adicionar_conhecimento("Renaissance Medallion Fund", "Medallion Fund: 66% ao ano (1988-2018). Usa modelos matematicos, machine learning, dados alternativos. Equipe de 200+ PhDs. Nao aceita capital externo desde 1993.", "renaissance", "sucesso")
    
    # Two Sigma
    enc.adicionar_conhecimento("Two Sigma Data Science", "Two Sigma: combina ciencia de dados com trading. Usa satellite imagery, credit card data, social media sentiment. Foco em alpha estatistico.", "two_sigma", "sucesso")
    
    # DE Shaw
    enc.adicionar_conhecimento("DE Shaw Quantitative", "DE Shaw: pioneiro em trading quantitativo (1988). Usa modelos estatisticos, arbitragem, market making. Foco em eficiencia de mercado.", "de_shaw", "sucesso")
    
    # Citadel
    enc.adicionar_conhecimento("Citadel Multi-Strategy", "Citadel: multi-strategy (equities, fixed income, commodities, FX). Usa tecnologia de ponta, latencia ultra-baixa. Foco em execucao eficiente.", "citadel", "sucesso")
    
    # Bridgewater
    enc.adicionar_conhecimento("Bridgewater Pure Alpha", "Pure Alpha: fundo macro global de Ray Dalio. Opera baseado em principios economicos (inflacao, crescimento). Usa alavancagem para amplificar retornos.", "bridgewater", "sucesso")
    
    # AQR Capital
    enc.adicionar_conhecimento("AQR Factor Investing", "AQR: factor investing (value, momentum, quality, low volatility). Usa academic research para construir portfolios. Foco em risk premia.", "aqr", "sucesso")
    
    # Winton Group
    enc.adicionar_conhecimento("Winton Trend Following", "Winton: trend following sistematico. Opera 100+ mercados. Usa modelos estatisticos para identificar e seguir tendencias.", "winton", "sucesso")
    
    # Man AHL
    enc.adicionar_conhecimento("Man AHL Systematic", "Man AHL: trading sistematico com machine learning. Combina momentum, mean reversion, carry. Foco em diversificacao de estrategias.", "man_ahl", "sucesso")
    
    logger.info("Elite traders e sistemas institucionais injetados com sucesso!")

if __name__ == '__main__':
    injetar_elite()
