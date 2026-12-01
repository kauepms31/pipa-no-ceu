"""Tudo que se mexe no céu: a pipa do jogador, obstáculos e coletáveis.

Cada classe tem:
  - atualizar(dt, ...)  -> move o objeto (dt = segundos desde o último frame)
  - desenhar(tela)      -> desenha o objeto com formas geométricas
  - vivo                -> vira False quando o objeto sai da tela e pode ser apagado
"""

import math
import random

import pygame

from config import (ALTURA, ANCORA, CORES_PIPAS, LARGURA, LIMITE_CHAO,
                    LIMITE_DIREITA, LIMITE_ESQUERDA, LIMITE_TOPO, PRETO,
                    VERMELHO, AMARELO)
from utilitarios import (circulo_toca_polilinha, circulos_colidem,
                         curva_bezier, girar_ponto, limitar)


# ====================================================================
# Desenho compartilhado
# ====================================================================
def desenhar_pipa(tela, x, y, cor1, cor2, angulo=0.0, escala=1.0):
    """Desenha uma pipa em formato de losango, com as duas metades coloridas."""
    def p(px, py):
        rx, ry = girar_ponto(px * escala, py * escala, angulo)
        return (x + rx, y + ry)

    topo, direita, baixo, esquerda = p(0, -20), p(16, -4), p(0, 22), p(-16, -4)
    pygame.draw.polygon(tela, cor1, [topo, baixo, esquerda])
    pygame.draw.polygon(tela, cor2, [topo, direita, baixo])
    pygame.draw.polygon(tela, PRETO, [topo, direita, baixo, esquerda], 1)
    # varetas
    pygame.draw.line(tela, (110, 80, 50), topo, baixo, 1)
    pygame.draw.line(tela, (110, 80, 50), esquerda, direita, 1)


def desenhar_rabiola(tela, pontos, cor):
    if len(pontos) < 2:
        return
    pygame.draw.lines(tela, (60, 60, 60), False, pontos, 1)
    for i, (rx, ry) in enumerate(pontos[2::3]):
        c = cor if i % 2 == 0 else AMARELO
        pygame.draw.polygon(tela, c, [(rx - 5, ry - 3), (rx + 5, ry + 3),
                                      (rx + 5, ry - 3), (rx - 5, ry + 3)])


def atualizar_rabiola(pontos, inicio_x, inicio_y, vento, espacamento=7):
    """Cada pedaço da rabiola segue o anterior, como uma corrente."""
    pontos[0] = (inicio_x, inicio_y)
    for i in range(1, len(pontos)):
        ax, ay = pontos[i - 1]
        bx, by = pontos[i]
        # a gravidade puxa para baixo e o vento empurra para trás
        by += 1.2
        bx -= 0.4 + vento * 0.3
        dx, dy = bx - ax, by - ay
        d = math.hypot(dx, dy) or 1
        pontos[i] = (ax + dx / d * espacamento, ay + dy / d * espacamento)


# ====================================================================
# Pipa do jogador
# ====================================================================
class PipaJogador:
    RAIO = 16

    def __init__(self):
        self.cor1, self.cor2 = (230, 50, 60), (250, 220, 60)
        self.reiniciar()

    def reiniciar(self):
        self.x, self.y = 360.0, 200.0
        self.vx = self.vy = 0.0
        self.angulo = 0.0
        self.invencivel = 0.0
        self.rabiola = [(self.x, self.y + 20)] * 16

    # ------------------------------------------------------------
    def atualizar(self, dt, entrada_x, entrada_y, vento, peso):
        """entrada_x/entrada_y vão de -1 a 1 (teclado).
        peso < 1 deixa o controle mais lento (fase com chuva)."""
        aceleracao = 950 * peso
        self.vx += (entrada_x * aceleracao + vento * 70) * dt
        self.vy += (entrada_y * aceleracao + 45 / peso) * dt  # leve queda
        atrito = 2.6
        self.vx -= self.vx * atrito * dt
        self.vy -= self.vy * atrito * dt
        self.x += self.vx * dt
        self.y += self.vy * dt

        if not LIMITE_ESQUERDA <= self.x <= LIMITE_DIREITA:
            self.x = limitar(self.x, LIMITE_ESQUERDA, LIMITE_DIREITA)
            self.vx = 0
        if not LIMITE_TOPO <= self.y <= LIMITE_CHAO:
            self.y = limitar(self.y, LIMITE_TOPO, LIMITE_CHAO)
            self.vy = 0

        # a pipa inclina para o lado que está indo
        self.angulo = limitar(self.vx * 0.06, -25, 25)
        atualizar_rabiola(self.rabiola, self.x, self.y + 20, vento)
        self.invencivel = max(0.0, self.invencivel - dt)

    def altura_normalizada(self):
        """0 = voando baixo, 1 = no topo da tela."""
        return 1 - (self.y - LIMITE_TOPO) / (LIMITE_CHAO - LIMITE_TOPO)

    def pontos_linha(self):
        """Pontos da linha, da mão do Tico até a pipa (curva com barriga)."""
        meio_x = (ANCORA[0] + self.x) / 2
        meio_y = (ANCORA[1] + self.y) / 2
        distancia = math.hypot(self.x - ANCORA[0], self.y - ANCORA[1])
        controle = (meio_x + 20, meio_y + distancia * 0.18)
        return curva_bezier(ANCORA, controle, (self.x, self.y + 4), 18)

    # ------------------------------------------------------------
    def desenhar(self, tela, tempo):
        piscando = self.invencivel > 0 and int(tempo * 12) % 2 == 0
        pygame.draw.lines(tela, (235, 235, 235), False, self.pontos_linha(), 1)
        if piscando:
            return
        desenhar_rabiola(tela, self.rabiola, self.cor1)
        desenhar_pipa(tela, self.x, self.y, self.cor1, self.cor2, self.angulo)


# ====================================================================
# Obstáculos
# ====================================================================
class Entidade:
    """Base para tudo que vem da direita e anda para a esquerda."""

    def __init__(self, x, y):
        self.x, self.y = x, y
        self.vivo = True

    def andar(self, dt, velocidade):
        self.x -= velocidade * dt
        if self.x < -320 or self.y > ALTURA + 60:
            self.vivo = False


class TorreFios(Entidade):
    """Dois postes com fios entre eles. Encostar a pipa nos fios = perde a pipa."""

    DISTANCIA = 250

    def __init__(self):
        topo = random.randint(240, LIMITE_CHAO - 10)
        super().__init__(LARGURA + 40, topo)

    def atualizar(self, dt, velocidade, tempo):
        self.andar(dt, velocidade)

    def fios(self):
        """Lista de fios; cada fio é uma lista de pontos com uma barriga."""
        resultado = []
        for desnivel in (0, 12, 24):
            a = (self.x, self.y + desnivel)
            b = (self.x + self.DISTANCIA, self.y + desnivel)
            meio = (self.x + self.DISTANCIA / 2, self.y + desnivel + 30)
            resultado.append(curva_bezier(a, meio, b, 10))
        return resultado

    def postes(self):
        return [[(self.x, self.y - 10), (self.x, ALTURA)],
                [(self.x + self.DISTANCIA, self.y - 10),
                 (self.x + self.DISTANCIA, ALTURA)]]

    def colide_com_pipa(self, pipa):
        for linha in self.fios() + self.postes():
            if circulo_toca_polilinha(pipa.x, pipa.y, pipa.RAIO - 3, linha):
                return True
        return False

    def desenhar(self, tela, tempo):
        for poste in self.postes():
            pygame.draw.line(tela, (90, 80, 75), poste[0], poste[1], 6)
            x = poste[0][0]
            pygame.draw.line(tela, (90, 80, 75), (x - 16, self.y - 4),
                             (x + 16, self.y - 4), 4)
        for fio in self.fios():
            pygame.draw.lines(tela, (30, 30, 30), False, fio, 2)


class Urubu(Entidade):
    RAIO = 14

    def __init__(self):
        super().__init__(LARGURA + 40, random.randint(60, LIMITE_CHAO - 30))
        self.base_y = self.y
        self.fase_onda = random.uniform(0, math.tau)
        self.velocidade_extra = random.randint(30, 90)

    def atualizar(self, dt, velocidade, tempo):
        self.andar(dt, velocidade + self.velocidade_extra)
        self.y = self.base_y + math.sin(tempo * 2 + self.fase_onda) * 28

    def colide_com_pipa(self, pipa):
        return circulos_colidem(self.x, self.y, self.RAIO,
                                pipa.x, pipa.y, pipa.RAIO - 2)

    def desenhar(self, tela, tempo):
        bater = math.sin(tempo * 12 + self.fase_onda) * 9
        corpo = (self.x, self.y)
        asa_esq = (self.x - 20, self.y - bater)
        asa_dir = (self.x + 20, self.y - bater)
        pygame.draw.lines(tela, PRETO, False,
                          [asa_esq, (self.x - 8, self.y - 3), corpo,
                           (self.x + 8, self.y - 3), asa_dir], 4)
        pygame.draw.circle(tela, (200, 120, 110), (int(self.x - 4), int(self.y - 2)), 3)


class PipaCerol(Entidade):
    """Pipa do Zé Cerol. Encostar nela ou deixar ela tocar sua linha corta a sua pipa."""

    RAIO = 17

    def __init__(self):
        super().__init__(LARGURA + 60, random.randint(70, LIMITE_CHAO - 60))
        self.base_y = self.y
        self.fase_onda = random.uniform(0, math.tau)
        self.rabiola = [(self.x, self.y + 20)] * 10

    def ancora(self):
        return (self.x + 280, ALTURA + 30)

    def atualizar(self, dt, velocidade, tempo):
        self.andar(dt, velocidade * 0.75)
        self.y = self.base_y + math.sin(tempo * 1.6 + self.fase_onda) * 40
        atualizar_rabiola(self.rabiola, self.x, self.y + 20, 0)

    def colide_com_pipa(self, pipa):
        return circulos_colidem(self.x, self.y, self.RAIO,
                                pipa.x, pipa.y, pipa.RAIO - 2)

    def corta_linha(self, pontos_linha):
        """Só o trecho de cima da linha (perto da pipa) pode ser cortado,
        como numa disputa de verdade no céu. Assim dá para escapar
        mergulhando a pipa por baixo da pipa com cerol."""
        trecho_de_cima = pontos_linha[-6:]
        return circulo_toca_polilinha(self.x, self.y, self.RAIO - 4, trecho_de_cima)

    def desenhar(self, tela, tempo):
        ax, ay = self.ancora()
        brilho = (255, 120, 120) if int(tempo * 8) % 2 else (200, 60, 60)
        pygame.draw.line(tela, brilho, (self.x, self.y + 4), (ax, ay), 1)
        desenhar_rabiola(tela, self.rabiola, PRETO)
        desenhar_pipa(tela, self.x, self.y, PRETO, VERMELHO,
                      math.sin(tempo * 3 + self.fase_onda) * 12)
        # caveirinha no meio, para o jogador reconhecer o perigo
        pygame.draw.circle(tela, (240, 240, 240), (int(self.x), int(self.y - 2)), 4)


# ====================================================================
# Coletáveis
# ====================================================================
class PipaVoada(Entidade):
    """Pipa sem dono caindo devagar. Apare com a pipa ou com a linha."""

    RAIO = 14

    def __init__(self):
        super().__init__(random.randint(420, LARGURA + 80), -30)
        self.cor1, self.cor2 = random.choice(CORES_PIPAS)
        self.fase_onda = random.uniform(0, math.tau)
        self.velocidade_queda = random.uniform(38, 60)
        self.rabiola = [(self.x, self.y + 18)] * 8

    def atualizar(self, dt, velocidade, tempo):
        self.andar(dt, velocidade * 0.55)
        self.y += self.velocidade_queda * dt
        self.x += math.sin(tempo * 2 + self.fase_onda) * 30 * dt
        atualizar_rabiola(self.rabiola, self.x, self.y + 18, 0, 6)

    def tocou_pipa(self, pipa):
        return circulos_colidem(self.x, self.y, self.RAIO,
                                pipa.x, pipa.y, pipa.RAIO + 4)

    def tocou_linha(self, pontos_linha):
        return circulo_toca_polilinha(self.x, self.y, self.RAIO - 2, pontos_linha)

    def desenhar(self, tela, tempo):
        desenhar_rabiola(tela, self.rabiola, self.cor1)
        angulo = math.sin(tempo * 4 + self.fase_onda) * 35
        desenhar_pipa(tela, self.x, self.y, self.cor1, self.cor2, angulo, 0.85)


class Carretel(Entidade):
    """Carretel de linha: dá uma pipa extra."""

    RAIO = 13

    def __init__(self):
        super().__init__(LARGURA + 30, random.randint(70, LIMITE_CHAO - 20))
        self.base_y = self.y

    def atualizar(self, dt, velocidade, tempo):
        self.andar(dt, velocidade * 0.8)
        self.y = self.base_y + math.sin(tempo * 3) * 10

    def tocou_pipa(self, pipa):
        return circulos_colidem(self.x, self.y, self.RAIO,
                                pipa.x, pipa.y, pipa.RAIO + 4)

    def desenhar(self, tela, tempo):
        x, y = int(self.x), int(self.y)
        pygame.draw.circle(tela, (255, 250, 200), (x, y), 17, 2)
        pygame.draw.rect(tela, (170, 110, 60), (x - 11, y - 10, 22, 20), border_radius=3)
        pygame.draw.rect(tela, (245, 245, 245), (x - 7, y - 6, 14, 12))
        for i in range(-5, 6, 3):
            pygame.draw.line(tela, (180, 180, 180), (x - 7, y + i), (x + 7, y + i), 1)


# ====================================================================
# Efeitos
# ====================================================================
class TextoFlutuante:
    """Textinho que sobe e some (ex.: '+50', 'Cortaram!')."""

    def __init__(self, x, y, texto, cor):
        self.x, self.y = x, y
        self.texto, self.cor = texto, cor
        self.vida = 1.2
        self.vivo = True

    def atualizar(self, dt):
        self.y -= 40 * dt
        self.vida -= dt
        self.vivo = self.vida > 0


class Particula:
    def __init__(self, x, y, cor):
        self.x, self.y = x, y
        angulo = random.uniform(0, math.tau)
        forca = random.uniform(60, 200)
        self.vx, self.vy = math.cos(angulo) * forca, math.sin(angulo) * forca
        self.cor = cor
        self.vida = random.uniform(0.4, 0.9)
        self.vivo = True

    def atualizar(self, dt):
        self.vy += 300 * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vida -= dt
        self.vivo = self.vida > 0

    def desenhar(self, tela):
        pygame.draw.rect(tela, self.cor, (int(self.x), int(self.y), 4, 4))
