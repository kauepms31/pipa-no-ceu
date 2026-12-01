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
            self.musica = self._musica()
            self.canal_musica = self.musica.play(loops=-1)  # toca em loop
            if self.canal_musica:
                self.canal_musica.set_volume(0.35)
        except Exception:  # sem áudio disponível
            self.sons = {}
            self.canal_musica = None

    # ------------------------------------------------------------ música
    # Melodia original do grupo, em dó maior, 4 compassos (8 s) que se repetem.
    # Cada número é uma nota MIDI (60 = dó central); 0 é pausa. Uma nota por colcheia.
    MELODIA = [72, 74, 76, 79, 76, 74, 72, 74,
               76, 79, 81, 79, 76, 74, 76, 0,
               72, 74, 76, 79, 81, 79, 76, 74,
               72, 74, 72, 67, 69, 71, 72, 0]
    BAIXO = [48, 55, 48, 55, 41, 48, 41, 48,   # dó, fá
             43, 50, 43, 50, 48, 55, 48, 43]   # sol, dó  (uma nota por semínima)

    def _musica(self):
        """Gera a música de fundo somando uma melodia e uma linha de baixo."""
        colcheia = 0.25
        total = int(self.frequencia * colcheia * len(self.MELODIA))
        amostras = [0.0] * total

        def nota(midi, inicio, duracao, volume, timbre):
            if midi == 0:
                return
            f = 440 * 2 ** ((midi - 69) / 12)
            i0 = int(inicio * self.frequencia)
            n = int(duracao * self.frequencia)
            for i in range(n):
                if i0 + i >= total:
                    break
                t = i / self.frequencia
                envelope = min(1.0, i / 200) * (1 - i / n) ** 1.5
                onda = math.sin(2 * math.pi * f * t)
                if timbre == "flauta":
                    onda += 0.25 * math.sin(2 * math.pi * 2 * f * t)
                amostras[i0 + i] += onda * envelope * volume

        for k, midi in enumerate(self.MELODIA):
            nota(midi, k * colcheia, colcheia * 0.95, 0.30, "flauta")
        for k, midi in enumerate(self.BAIXO):
            nota(midi, k * colcheia * 2, colcheia * 1.9, 0.35, "baixo")
        return self._amostras_para_som(amostras)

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
            except Exception:  # navegador sem som liberado: segue em silêncio
                pass

    def alternar(self):
        """Tecla M: liga/desliga os efeitos e a música."""
        self.ligado = not self.ligado
        if self.canal_musica:
            if self.ligado:
                self.canal_musica.unpause()
            else:
                self.canal_musica.pause()
