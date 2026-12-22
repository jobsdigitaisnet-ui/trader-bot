import sys
import os
sys.path.insert(0, '/home/userland/central_digital/trader')

from enciclopedia_trading import EnciclopediaTrading
from loguru import logger

def injetar_sabedoria_traders():
    enc = EnciclopediaTrading()
    
    # ============================================
    # ICT - SMART MONEY CONCEPTS (Michael Huddleston)
    # ============================================
    enc.adicionar_conhecimento(
        "ICT Order Block Compra",
        "Order Block de alta: ultimo candle de baixa antes de movimento forte de alta que rompe estrutura. Preco deve retornar ao OB e rejeitar. Entrada no retorno ao OB, stop abaixo do OB, alvo no proximo liquidity pool. Taxa de acerto reportada: 65-70% em timeframe 15m-1h.",
        "ict_smc",
        "sucesso"
    )
    
    enc.adicionar_conhecimento(
        "ICT Fair Value Gap (FVG)",
        "FVG de alta: gap entre candle 1 e candle 3 quando candle 2 tem corpo grande. Preco tende a retornar para preencher o FVG. Entrada no preenchimento de 50% do FVG, stop abaixo do FVG, alvo no topo do swing. Nao operar FVG contra tendencia maior.",
        "ict_smc",
        "sucesso"
    )
    
    enc.adicionar_conhecimento(
        "ICT Liquidity Sweep",
        "Sweep de liquidez: preco rompe minimo/maximo anterior rapidamente e reverte. Sinal forte de reversao quando ocorre em HTF (1h+). Entrada na reversao apos sweep, stop abaixo do sweep, alvo no liquidity pool oposto. Taxa: 60-65%.",
        "ict_smc",
        "sucesso"
    )
    
    enc.adicionar_conhecimento(
        "ICT Erro: Operar contra HTF bias",
        "Operar compra em LTF quando HTF (4h/diario) esta em estrutura de baixa. Smart Money opera a favor do HTF. Nunca contra. Erro classico de iniciantes.",
        "ict_smc",
        "fracasso"
    )
    
    # ============================================
    # WYCKOFF - Richard Wyckoff (1930)
    # ============================================
    enc.adicionar_conhecimento(
        "Wyckoff Fase de Acumulacao",
        "Fase de acumulacao: preco lateraliza apos queda prolongada. Eventos: PS (Preliminary Support), SC (Selling Climax), AR (Automatic Rally), ST (Secondary Test). Entrada no ST ou Spring (falso rompimento do suporte). Alvo: amplitude da fase projetada para cima.",
        "wyckoff",
        "sucesso"
    )
    
    enc.adicionar_conhecimento(
        "Wyckoff Spring (Armadilha de Baixa)",
        "Spring: preco rompe suporte da fase de acumulacao e volta rapidamente para dentro do range. Sinal de que smart money absorveu oferta. Entrada no retorno ao range, stop abaixo do spring, alvo no topo do range. Taxa: 70%+ quando confirmado com volume.",
        "wyckoff",
        "sucesso"
    )
    
    enc.adicionar_conhecimento(
        "Wyckoff Upthrust (Armadilha de Alta)",
        "Upthrust: preco rompe resistencia da fase de distribuicao e volta rapidamente. Sinal de distribuicao. Entrada na volta para o range, stop acima do upthrust, alvo no fundo do range. Operar como venda.",
        "wyckoff",
        "sucesso"
    )
    
    enc.adicionar_conhecimento(
        "Wyckoff Erro: Operar no meio do range",
        "Operar no meio da fase de acumulacao/distribuicao sem esperar ST, Spring ou Upthrust. Wyckoff exige paciencia para os pontos de entrada especificos. Operar no meio = ruido.",
        "wyckoff",
        "fracasso"
    )
    
    # ============================================
    # PRICE ACTION - Al Brooks
    # ============================================
    enc.adicionar_conhecimento(
        "Al Brooks Signal Bar de Compra",
        "Signal bar de compra: candle de alta com corpo forte, sombra inferior pequena, fechamento perto da maxima. Deve ocorrer em suporte ou apos pullback em tendencia de alta. Entrada 1 tick acima da maxima da signal bar. Stop 1 tick abaixo da minima.",
        "price_action",
        "sucesso"
    )
    
    enc.adicionar_conhecimento(
        "Al Brooks Second Entry Buy",
        "Second Entry Buy: duas tentativas de reversao para baixa falham. Primeira perna de baixa, pullback, segunda perna de baixa que falha. Entrada na superacao da maxima do candle de falha. Alta probabilidade em tendencia de alta. Taxa: 60-65%.",
        "price_action",
        "sucesso"
    )
    
    enc.adicionar_conhecimento(
        "Al Brooks Measuring Move",
        "Measuring Move (Movimento de Medida): em tendencia forte, o segundo perna tende a ter tamanho similar ao primeiro. Usar para projetar alvo. Se primeira perna foi 100 pips, segunda perna provavelmente sera 100 pips a partir do inicio do pullback.",
        "price_action",
        "sucesso"
    )
    
    enc.adicionar_conhecimento(
        "Al Brooks Erro: Trading em doji bars",
        "Operar em doji bars ou candles com corpo pequeno e sombras longas. Doji representa indecisao. Al Brooks: nunca entrar em doji. Esperar candle de confirmacao com corpo forte.",
        "price_action",
        "fracasso"
    )
    
    # ============================================
    # TURTLE TRADERS - Richard Dennis (1983)
    # ============================================
    enc.adicionar_conhecimento(
        "Turtle System 1: Breakout 20 dias",
        "System 1: Comprar quando preco rompe maxima dos ultimos 20 dias. Vender quando rompe minima dos ultimos 20 dias. Filtro: ignorar sinal se o breakout anterior foi vencedor (esperar falha). Stop: 2 ATR. Alvo: trailing stop de 10 dias. Fez $100M+ nos anos 80.",
        "turtle_traders",
        "sucesso"
    )
    
    enc.adicionar_conhecimento(
        "Turtle System 2: Breakout 55 dias",
        "System 2: Comprar quando preco rompe maxima dos ultimos 55 dias. Vender quando rompe minima dos ultimos 55 dias. Sem filtro de falha anterior. Stop: 2 ATR. Alvo: trailing stop de 20 dias. Menos trades, mais confiavel que System 1.",
        "turtle_traders",
        "sucesso"
    )
    
    enc.adicionar_conhecimento(
        "Turtle Position Sizing com ATR",
        "Tamanho da posicao: 1% do capital / (2 x ATR). Exemplo: conta $10000, ATR = $50, posicao = 100 / 100 = 1 unidade. Ajustar conforme volatilidade. Nunca arriscar mais de 2% em um unico trade.",
        "turtle_traders",
        "sucesso"
    )
    
    enc.adicionar_conhecimento(
        "Turtle Erro: Nao seguir o sistema mecanicamente",
        "Turtle falhou quando traders adicionaram julgamento humano. O sistema e 100% mecanico. Se o sinal aparece, executa. Se nao aparece, nao executa. Hesitacao = perda de edge.",
        "turtle_traders",
        "fracasso"
    )
    
    # ============================================
    # LARRY WILLIAMS - Volatilidade e Rompimento
    # ============================================
    enc.adicionar_conhecimento(
        "Larry Williams Volatility Breakout",
        "Volatility Breakout: calcular range do dia anterior (max - min). Entrada quando preco rompe max + (range x 0.6) para compra, ou min - (range x 0.6) para venda. Stop no extremo oposto do range. Alvo: 2x o range. Funciona melhor em commodities e crypto.",
        "larry_williams",
        "sucesso"
    )
    
    enc.adicionar_conhecimento(
        "Larry Williams Oops Setup",
        "Oops Setup: quando abertura do dia esta abaixo da minima do dia anterior (gap de baixa) e preco reverte para cima. Entrada na superacao da minima do dia anterior. Stop abaixo da abertura. Alvo: maxima do dia anterior. Taxa: 65%+.",
        "larry_williams",
        "sucesso"
    )
    
    enc.adicionar_conhecimento(
        "Larry Williams Erro: Operar em dias de noticia",
        "Operar Volatility Breakout em dias de FOMC, NFP, CPI. A volatilidade de noticia distorce os ranges e causa falsos breakouts. Larry Williams: evitar dias de alto impacto macro.",
        "larry_williams",
        "fracasso"
    )
    
    # ============================================
    # GESTÃO DE RISCO - Paul Tudor Jones
    # ============================================
    enc.adicionar_conhecimento(
        "Paul Tudor Jones: Losers Average Losers",
        "Nunca fazer media de perda. Se o trade esta contra voce, corte. Media de perda em posicao perdedora e a principal causa de quebradeira. Regra: stop e sagrado, nunca mover contra a posicao.",
        "gestao_risco",
        "sucesso"
    )
    
    enc.adicionar_conhecimento(
        "Paul Tudor Jones: 5% Rule",
        "Nunca arriscar mais de 5% do capital em um unico dia de trading. Se perdeu 5% hoje, pare. Amanha e outro dia. Preservacao de capital > lucro.",
        "gestao_risco",
        "sucesso"
    )
    
    enc.adicionar_conhecimento(
        "Ed Seykota: Trend is Your Friend",
        "Operar a favor da tendencia. Nao tentar adivinhar topos e fundos. Se a tendencia e de alta, so comprar. Se e de baixa, so vender. Tops e fundos sao para amadores.",
        "gestao_risco",
        "sucesso"
    )
    
    logger.info(f"Sabedoria de traders injetada: ICT, Wyckoff, Price Action, Turtle, Larry Williams, Gestao de Risco")

if __name__ == '__main__':
    injetar_sabedoria_traders()
