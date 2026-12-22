import numpy as np
from loguru import logger

class VolumeProfile:
    def __init__(self, num_bins=24):
        self.num_bins = num_bins
    
    def analisar(self, candles):
        if not candles or len(candles) < 10:
            return None
        highs = np.array([c['high'] for c in candles])
        lows = np.array([c['low'] for c in candles])
        closes = np.array([c['close'] for c in candles])
        volumes = np.array([c['volume'] for c in candles])
        typical_prices = (highs + lows + closes) / 3
        vwap = np.sum(typical_prices * volumes) / np.sum(volumes)
        preco_min = np.min(lows)
        preco_max = np.max(highs)
        bins = np.linspace(preco_min, preco_max, self.num_bins + 1)
        volume_por_bin = np.zeros(self.num_bins)
        centro_bins = (bins[:-1] + bins[1:]) / 2
        for i in range(len(candles)):
            h, l, v = highs[i], lows[i], volumes[i]
            for j in range(self.num_bins):
                if h >= bins[j] and l <= bins[j+1]:
                    overlap = min(h, bins[j+1]) - max(l, bins[j])
                    total_range = h - l if h > l else 1
                    volume_por_bin[j] += v * (overlap / total_range)
        poc_idx = np.argmax(volume_por_bin)
        poc = centro_bins[poc_idx]
        volume_total = np.sum(volume_por_bin)
        volume_ordenado = np.sort(volume_por_bin)[::-1]
        volume_acumulado = np.cumsum(volume_ordenado)
        idx_70 = np.searchsorted(volume_acumulado, volume_total * 0.7)
        threshold = volume_ordenado[idx_70] if idx_70 < len(volume_ordenado) else 0
        bins_va = np.where(volume_por_bin >= threshold)[0]
        vah = centro_bins[np.max(bins_va)] if len(bins_va) > 0 else poc
        val = centro_bins[np.min(bins_va)] if len(bins_va) > 0 else poc
        return {'poc': poc, 'vah': vah, 'val': val, 'vwap': vwap, 'volume_total': volume_total}
