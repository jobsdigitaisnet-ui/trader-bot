from loguru import logger

class ConsecutiveLossProtection:
    """Reduz risco após perdas consecutivas"""
    
    def __init__(self, risco_base=0.01):
        self.risco_base = risco_base
        self.perdas_consecutivas = 0
        self.multiplicadores = {
            0: 1.0,    # Normal
            1: 1.0,    # 1 perda = normal
            2: 0.5,    # 2 perdas = 50% do risco
            3: 0.25,   # 3 perdas = 25% do risco
            4: 0.10    # 4+ perdas = 10% do risco
        }
    
    def registrar_resultado(self, foi_lucro):
        if foi_lucro:
            self.perdas_consecutivas = 0
            logger.info("✅ Vitória! Resetando contador de perdas")
        else:
            self.perdas_consecutivas += 1
            logger.warning(f"⚠️ Perda consecutiva #{self.perdas_consecutivas}")
    
    def get_multiplicador_risco(self):
        if self.perdas_consecutivas >= 4:
            mult = self.multiplicadores[4]
        else:
            mult = self.multiplicadores.get(self.perdas_consecutivas, 1.0)
        
        risco_ajustado = self.risco_base * mult
        
        if mult < 1.0:
            logger.warning(f"🛡️ Proteção ativa: Risco reduzido para {risco_ajustado*100:.2f}% ({mult*100:.0f}% do normal)")
        
        return mult, risco_ajustado
