"""Funções de apoio: geometria (colisões) e desenho de texto."""

import math

import pygame


# ------------------------------------------------------------ matemática
def limitar(valor, minimo, maximo):
    """Prende um valor entre mínimo e máximo."""
    return max(minimo, min(maximo, valor))


def misturar_cor(c1, c2, t):
    """Interpola duas cores RGB (t=0 -> c1, t=1 -> c2)."""
    return tuple(int(a + (b - a) * t) for a, b in zip(c1, c2))


def distancia_ponto_segmento(px, py, ax, ay, bx, by):
    """Menor distância entre o ponto P e o segmento AB."""
    dx, dy = bx - ax, by - ay
    comprimento2 = dx * dx + dy * dy
    if comprimento2 == 0:
        return math.hypot(px - ax, py - ay)
    t = limitar(((px - ax) * dx + (py - ay) * dy) / comprimento2, 0.0, 1.0)
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def circulo_toca_polilinha(cx, cy, raio, pontos):
    """True se o círculo (cx, cy, raio) encosta em alguma parte da linha."""
    for i in range(len(pontos) - 1):
        (ax, ay), (bx, by) = pontos[i], pontos[i + 1]
        if distancia_ponto_segmento(cx, cy, ax, ay, bx, by) < raio:
            return True
    return False


def circulos_colidem(x1, y1, r1, x2, y2, r2):
    return math.hypot(x1 - x2, y1 - y2) < r1 + r2


def curva_bezier(p0, p1, p2, quantidade=16):
    """Pontos de uma curva de Bézier quadrática (usada para a linha da pipa)."""
    pontos = []
    for i in range(quantidade + 1):
        t = i / quantidade
        u = 1 - t
        x = u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0]
        y = u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1]
        pontos.append((x, y))
    return pontos


def girar_ponto(x, y, angulo_graus):
    a = math.radians(angulo_graus)
    return (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a))


# ------------------------------------------------------------ texto
_fontes = {}


def fonte(tamanho):
    """Fonte padrão do Pygame, guardada em cache para não recriar todo frame."""
    if tamanho not in _fontes:
        _fontes[tamanho] = pygame.font.Font(None, tamanho)
    return _fontes[tamanho]


def escrever(tela, texto, tamanho, cor, centro=None, topo_esquerda=None,
             sombra=True):
    """Escreve um texto na tela, com sombra para dar leitura sobre o céu."""
    f = fonte(tamanho)
    imagem = f.render(texto, True, cor)
    if centro is not None:
        retangulo = imagem.get_rect(center=centro)
    else:
        retangulo = imagem.get_rect(topleft=topo_esquerda or (0, 0))
    if sombra:
        sombra_img = f.render(texto, True, (0, 0, 0))
        tela.blit(sombra_img, retangulo.move(2, 2))
    tela.blit(imagem, retangulo)
    return retangulo


def quebrar_texto(texto, tamanho, largura_max):
    """Quebra um texto em várias linhas para caber na largura indicada.
    Respeita as quebras de linha (\\n) já escritas no texto."""
    f = fonte(tamanho)
    linhas = []
    for paragrafo in texto.split("\n"):
        atual = ""
        for palavra in paragrafo.split(" "):
            teste = (atual + " " + palavra).strip()
            if f.size(teste)[0] <= largura_max:
                atual = teste
            else:
                if atual:
                    linhas.append(atual)
                atual = palavra
        linhas.append(atual)
    return linhas
