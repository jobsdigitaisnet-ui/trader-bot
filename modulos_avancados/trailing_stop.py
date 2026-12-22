from loguru import logger

class TrailingStop:
    def __init__(self, exchange, trailing_percent=0.02, min_profit_to_activate=0.01):
        self.exchange = exchange
        self.trailing_percent = trailing_percent
        self.min_profit_to_activate = min_profit_to_activate
        self.posicoes_ativas = {}

    def atualizar_trailing_stop(self, symbol, preco_atual):
        if symbol not in self.posicoes_ativas:
            return None
        posicao = self.posicoes_ativas[symbol]
        if preco_atual > posicao['maximo']:
            posicao['maximo'] = preco_atual
        lucro_pct = (preco_atual - posicao['preco_entrada']) / posicao['preco_entrada']
        if lucro_pct >= self.min_profit_to_activate:
            novo_stop = posicao['maximo'] * (1 - self.trailing_percent)
            if novo_stop > posicao['stop_atual']:
                posicao['stop_atual'] = novo_stop
                logger.info(f"Trailing Stop {symbol}: {posicao['stop_atual']:.2f} (max: {posicao['maximo']:.2f})")
        return posicao['stop_atual']

    def registrar_posicao(self, symbol, preco_entrada, stop_inicial):
        self.posicoes_ativas[symbol] = {
            'preco_entrada': preco_entrada,
            'stop_atual': stop_inicial,
            'maximo': preco_entrada
        }
        logger.info(f"Posicao registrada: {symbol} @ {preco_entrada}, Stop: {stop_inicial}")

    def remover_posicao(self, symbol):
        if symbol in self.posicoes_ativas:
            del self.posicoes_ativas[symbol]
            logger.info(f"Posicao removida: {symbol}")
