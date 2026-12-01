"""Efeitos sonoros sintetizados por código (o jogo não precisa de arquivos de áudio).

Se o computador não tiver placa de som, o jogo continua funcionando em silêncio.
"""

import array
import math
import random

import pygame


class Audio:
    def __init__(self):
        self.ligado = True
        self.sons = {}
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(22050, -16, 1)
            self.frequencia, _, self.canais = pygame.mixer.get_init()
            self.sons = {
                "aparar": self._tons([660, 880, 1100], 0.07),
                "carretel": self._tons([520, 660, 780, 1040], 0.08),
                "perdeu": self._tons([400, 300, 200], 0.12, onda="quadrada"),
                "vento": self._ruido(0.6),
                "fase": self._tons([523, 659, 784, 1046], 0.12),
                "menu": self._tons([700], 0.04),
            }
        except Exception:  # sem áudio disponível
            self.sons = {}

    def _amostras_para_som(self, amostras):
        dados = array.array("h")
        for a in amostras:
            valor = int(max(-1.0, min(1.0, a)) * 12000)
            for _ in range(self.canais):
                dados.append(valor)
        return pygame.mixer.Sound(buffer=dados.tobytes())

    def _tons(self, frequencias, duracao, onda="seno"):
        amostras = []
        n = int(self.frequencia * duracao)
        for f in frequencias:
            for i in range(n):
                t = i / self.frequencia
                envelope = 1 - i / n
                fase = math.sin(2 * math.pi * f * t)
                if onda == "quadrada":
                    fase = 1.0 if fase > 0 else -1.0
                amostras.append(fase * envelope * 0.6)
        return self._amostras_para_som(amostras)

    def _ruido(self, duracao):
        n = int(self.frequencia * duracao)
        anterior = 0.0
        amostras = []
        for i in range(n):
            anterior = anterior * 0.95 + random.uniform(-1, 1) * 0.05  # ruído "abafado"
            envelope = math.sin(math.pi * i / n)
            amostras.append(anterior * envelope * 4)
        return self._amostras_para_som(amostras)

    def tocar(self, nome):
        if self.ligado and nome in self.sons:
            try:
                self.sons[nome].play()
            except Exception:
                pass
    def alternar(self):
        self.ligado = not self.ligado
