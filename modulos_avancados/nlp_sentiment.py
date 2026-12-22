import requests
import xml.etree.ElementTree as ET
from loguru import logger

class NLPSentiment:
    """Análise de sentimento via NLP em RSS de notícias crypto (Two Sigma)"""
    
    def __init__(self):
        self.historico_sentimento = []
        self.positivas = ['bull', 'surge', 'rally', 'breakout', 'adoption', 'etf', 'approval', 'growth', 'record', 'institutional', 'halving', 'upgrade', 'soar', 'jump', 'gain', 'bullish', 'moon']
        self.negativas = ['crash', 'dump', 'ban', 'hack', 'scam', 'bear', 'decline', 'regulation', 'lawsuit', 'seizure', 'liquidation', 'warning', 'drop', 'plunge', 'sell-off', 'bearish', 'fraud']

    def analisar_noticias_crypto(self, symbol='BTC'):
        try:
            # RSS Feed público do Cointelegraph (não requer API Key, padrão aberto)
            url = "https://cointelegraph.com/rss"
            headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
            r = requests.get(url, headers=headers, timeout=10)
            r.raise_for_status()
            
            # Parse do XML
            root = ET.fromstring(r.content)
            items = root.findall('.//item')[:15] # Pega as 15 notícias mais recentes
            
            score_bruto = 0
            noticias_analisadas = 0
            
            for item in items:
                title = item.find('title').text.lower() if item.find('title') is not None else ""
                desc = item.find('description').text.lower() if item.find('description') is not None else ""
                texto = title + ' ' + desc
                
                # Contagem de palavras-chave (Bag of Words)
                for palavra in self.positivas:
                    if palavra in texto:
                        score_bruto += 1
                for palavra in self.negativas:
                    if palavra in texto:
                        score_bruto -= 1
                        
                noticias_analisadas += 1
            
            # Normaliza score (-100 a +100)
            score_normalizado = max(-100, min(100, score_bruto * 8))
            
            if score_normalizado > 30: classificacao = "MUITO_POSITIVO"
            elif score_normalizado > 10: classificacao = "POSITIVO"
            elif score_normalizado < -30: classificacao = "MUITO_NEGATIVO"
            elif score_normalizado < -10: classificacao = "NEGATIVO"
            else: classificacao = "NEUTRO"
            
            self.historico_sentimento.append(score_normalizado)
            return score_normalizado, classificacao, f"{noticias_analisadas} notícias do RSS analisadas"
            
        except Exception as e:
            logger.error(f"Erro no NLP Sentiment (RSS): {e}")
            return 0, "NEUTRO", f"Erro RSS: {str(e)[:30]}"
