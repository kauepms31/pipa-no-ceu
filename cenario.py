"""Cenário desenhado por código: céu, nuvens, casas do morro, a laje do Tico e a chuva."""

import math
import random

import pygame

from config import ALTURA, ANCORA, LARGURA
from utilitarios import misturar_cor


class Cenario:
    def __init__(self, fase):
        self.fase = fase
        self.ceu = self._criar_ceu(*fase["ceu"])
        cor = fase["cidade"]
        self.camada_longe = self._criar_cidade(misturar_cor(cor, fase["ceu"][1], 0.55),
                                               60, 140, janelas=False)
        self.camada_perto = self._criar_cidade(cor, 80, 190, janelas=True)
        self.desloc_longe = 0.0
        self.desloc_perto = 0.0
        self.nuvens = [self._nova_nuvem(random.randint(0, LARGURA)) for _ in range(5)]
        self.gotas = [[random.randint(0, LARGURA), random.randint(0, ALTURA)]
                      for _ in range(140)] if fase["chuva"] else []

    # ------------------------------------------------------------ criação
    @staticmethod
    def _criar_ceu(cor_topo, cor_baixo):
        superficie = pygame.Surface((LARGURA, ALTURA))
        for y in range(ALTURA):
            pygame.draw.line(superficie, misturar_cor(cor_topo, cor_baixo, y / ALTURA),
                             (0, y), (LARGURA, y))
        return superficie

    @staticmethod
    def _criar_cidade(cor, altura_min, altura_max, janelas):
        """Gera uma faixa de casas do morro com o dobro da largura da tela,
        para poder rolar em loop sem emenda aparente."""
        largura = LARGURA * 2
        superficie = pygame.Surface((largura, ALTURA), pygame.SRCALPHA)
        x = 0
        while x < largura:
            w = random.randint(45, 95)
            h = random.randint(altura_min, altura_max)
            variacao = random.randint(-18, 18)
            c = tuple(max(0, min(255, v + variacao)) for v in cor)
            pygame.draw.rect(superficie, c, (x, ALTURA - h, w, h))
            if janelas:
                for jy in range(ALTURA - h + 14, ALTURA - 20, 28):
                    for jx in range(x + 8, x + w - 12, 22):
                        if random.random() < 0.6:
                            pygame.draw.rect(superficie, (60, 55, 60), (jx, jy, 10, 12))
                # caixa d'água azul em cima de algumas lajes
                if random.random() < 0.45:
                    pygame.draw.rect(superficie, (40, 110, 190),
                                     (x + w // 2 - 9, ALTURA - h - 14, 18, 14))
                # vergalhão aparecendo (laje "a construir")
                if random.random() < 0.3:
                    for v in range(3):
                        vx = x + 6 + v * 8
                        pygame.draw.line(superficie, (80, 70, 70),
                                         (vx, ALTURA - h), (vx, ALTURA - h - 10), 2)
            x += w + random.randint(0, 6)
        return superficie

    @staticmethod
    def _nova_nuvem(x):
        return {"x": x, "y": random.randint(30, 200),
                "escala": random.uniform(0.6, 1.3),
                "vel": random.uniform(8, 20)}

    # ------------------------------------------------------------ atualização
    def atualizar(self, dt, velocidade):
        largura = LARGURA * 2
        self.desloc_longe = (self.desloc_longe + velocidade * 0.15 * dt) % largura
        self.desloc_perto = (self.desloc_perto + velocidade * 0.35 * dt) % largura
        for n in self.nuvens:
            n["x"] -= (n["vel"] + velocidade * 0.05) * dt
            if n["x"] < -150:
                n.update(self._nova_nuvem(LARGURA + 100))
        for g in self.gotas:
            g[0] -= 140 * dt
            g[1] += 520 * dt
            if g[1] > ALTURA:
                g[0], g[1] = random.randint(0, LARGURA + 100), -10

    # ------------------------------------------------------------ desenho
    def desenhar_fundo(self, tela):
        tela.blit(self.ceu, (0, 0))
        if not self.fase["chuva"]:
            pygame.draw.circle(tela, (255, 235, 150), (LARGURA - 120, 90), 40)
        for n in self.nuvens:
            self._desenhar_nuvem(tela, n)
        for camada, desloc in ((self.camada_longe, self.desloc_longe),
                               (self.camada_perto, self.desloc_perto)):
            tela.blit(camada, (-desloc, 0))
            tela.blit(camada, (-desloc + LARGURA * 2, 0))

    @staticmethod
    def _desenhar_nuvem(tela, n):
        cor = (245, 245, 250)
        e = n["escala"]
        for dx, dy, r in ((0, 0, 26), (28, -10, 30), (58, 0, 24), (30, 8, 26)):
            pygame.draw.circle(tela, cor, (int(n["x"] + dx * e), int(n["y"] + dy * e)),
                               int(r * e))

    def desenhar_frente(self, tela, tempo):
        """Laje do Tico e o próprio Tico, sempre na frente de tudo."""
        topo_laje = ALTURA - 95
        pygame.draw.rect(tela, (120, 70, 55), (0, topo_laje + 10, 250, 95))
        for y in range(topo_laje + 18, ALTURA, 14):  # tijolinhos
            desloc = 0 if (y // 14) % 2 else 14
            for x in range(-desloc, 250, 28):
                pygame.draw.rect(tela, (100, 55, 45), (x, y, 28, 14), 1)
        pygame.draw.rect(tela, (160, 160, 160), (0, topo_laje, 255, 12))
        pygame.draw.rect(tela, (40, 110, 190), (20, topo_laje - 34, 44, 34))  # caixa d'água
        pygame.draw.rect(tela, (30, 90, 160), (16, topo_laje - 40, 52, 8))
        self._desenhar_tico(tela, 100, topo_laje, tempo)
        for g in self.gotas:
            pygame.draw.line(tela, (190, 200, 230), (g[0], g[1]), (g[0] - 4, g[1] + 12), 1)

    @staticmethod
    def _desenhar_tico(tela, x, chao, tempo):
        pele = (150, 95, 65)
        balanco = math.sin(tempo * 3) * 2
        # pernas
        pygame.draw.line(tela, (40, 60, 120), (x - 4, chao - 30), (x - 8, chao), 5)
        pygame.draw.line(tela, (40, 60, 120), (x + 4, chao - 30), (x + 8, chao), 5)
        # camiseta
        pygame.draw.rect(tela, (240, 200, 40), (x - 10, chao - 62, 20, 34), border_radius=4)
        # braço segurando a linha (vai até a âncora)
        pygame.draw.line(tela, pele, (x + 6, chao - 56), ANCORA, 5)
        pygame.draw.line(tela, pele, (x - 6, chao - 56), (x - 16, chao - 38 + balanco), 5)
        # cabeça + boné
        pygame.draw.circle(tela, pele, (x, chao - 74), 11)
        pygame.draw.rect(tela, (200, 40, 40), (x - 11, chao - 87, 22, 7))
        pygame.draw.rect(tela, (200, 40, 40), (x + 4, chao - 82, 14, 4))
        # carretel na mão
        pygame.draw.circle(tela, (170, 110, 60), ANCORA, 6)
