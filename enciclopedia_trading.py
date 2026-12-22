import chromadb
from sentence_transformers import SentenceTransformer
from datetime import datetime
from loguru import logger

class EnciclopediaTrading:
    def __init__(self):
        self.client = chromadb.PersistentClient(path="/home/userland/central_digital/trader/enciclopedia_db")
        self.collection = self.client.get_or_create_collection(name="sabedoria_trading")
        self.embedder = SentenceTransformer('all-MiniLM-L6-v2')
        logger.info("Enciclopedia inicializada")
    
    def adicionar_conhecimento(self, titulo, descricao, categoria, resultado=None):
        texto = f"{titulo}. {descricao}"
        embedding = self.embedder.encode(texto).tolist()
        doc_id = f"{categoria}_{datetime.now().strftime('%Y%m%d%H%M%S%f')}"
        metadata = {"categoria": categoria, "titulo": titulo, "resultado": resultado or "neutro", "data": datetime.now().isoformat()}
        self.collection.add(ids=[doc_id], embeddings=[embedding], documents=[texto], metadatas=[metadata])
        logger.info(f"Adicionado: {titulo}")
    
    def buscar_sabedoria(self, query, top_k=5):
        query_embedding = self.embedder.encode(query).tolist()
        results = self.collection.query(query_embeddings=[query_embedding], n_results=top_k)
        return results
    
    def analisar_setup(self, setup_descricao):
        casos = self.buscar_sabedoria(setup_descricao, top_k=5)
        if not casos['documents'] or not casos['documents'][0]:
            return {"taxa_acerto": 50, "recomendacao": "AGUARDAR", "casos": []}
        
        metadatas = casos['metadatas'][0]
        sucessos = sum(1 for m in metadatas if m.get('resultado') == 'sucesso')
        fracassos = sum(1 for m in metadatas if m.get('resultado') == 'fracasso')
        total = sucessos + fracassos
        taxa = (sucessos / total * 100) if total > 0 else 50
        
        recomendacao = "OPERAR" if taxa >= 65 else "AGUARDAR" if taxa >= 45 else "REJEITAR"
        
        return {
            "taxa_acerto": taxa,
            "recomendacao": recomendacao,
            "sucessos": sucessos,
            "fracassos": fracassos,
            "casos": casos['documents'][0]
        }

def popular_enciclopedia_inicial():
    enciclopedia = EnciclopediaTrading()
    
    enciclopedia.adicionar_conhecimento("Erro: Vender em tendencia forte", "Vender quando RSI sobrecomprado com ADX maior que 25. O mercado pode continuar subindo por dias.", "erro_classico", "fracasso")
    enciclopedia.adicionar_conhecimento("Erro: Medias Moveis em lateralizacao", "Usar cruzamento de SMA 50/200 em mercado lateral com ADX menor que 20. Gera sinais falsos.", "erro_classico", "fracasso")
    enciclopedia.adicionar_conhecimento("Erro: Operar em baixa liquidez", "Operar em feriados americanos ou madrugada. Spreads altos causam stops prematuros.", "erro_classico", "fracasso")
    enciclopedia.adicionar_conhecimento("Setup: MACD com Tendencia Forte", "Cruzamento de MACD com ADX maior que 25 e preco acima da SMA50. Taxa de acerto historica 73 por cento.", "setup_vencedor", "sucesso")
    enciclopedia.adicionar_conhecimento("Setup: RSI com Bollinger em Lateralizacao", "RSI menor que 30 com preco tocando banda inferior de Bollinger em mercado lateral ADX menor que 20. Taxa 68 por cento.", "setup_vencedor", "sucesso")
    enciclopedia.adicionar_conhecimento("Setup: Confluencia de 3 Indicadores", "Quando 3 ou mais indicadores concordam, probabilidade de acerto aumenta para 75 a 80 por cento.", "setup_vencedor", "sucesso")
    enciclopedia.adicionar_conhecimento("Padrao: Martelo apos 3 candles vermelhos", "Candle martelo apos 3 candles vermelhos consecutivos indica reversao. Taxa 65 por cento.", "padrao_candle", "sucesso")
    enciclopedia.adicionar_conhecimento("Padrao: Engolfo de Alta", "Candle verde engolfando completamente o candle vermelho anterior em suporte. Taxa 70 por cento.", "padrao_candle", "sucesso")
    enciclopedia.adicionar_conhecimento("Licao: Gestao de risco supera taxa de acerto", "Mesmo com 45 por cento de acerto e possivel lucrar se Risco Retorno for 1 para 2.", "licao_aprendida", "sucesso")
    enciclopedia.adicionar_conhecimento("Licao: Pausar apos 2 losses", "Apos 2 perdas seguidas, parar por 1 hora. Operar por vinganca causa perdas maiores.", "licao_aprendida", "sucesso")
    
    logger.info("Enciclopedia populada com 10 conhecimentos!")

if __name__ == '__main__':
    popular_enciclopedia_inicial()
