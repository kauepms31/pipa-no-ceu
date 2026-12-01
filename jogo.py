"""Classe principal do jogo: laço do jogo, telas (estados) e regras de cada fase.

Estados possíveis (self.estado):
  menu, como_jogar, ranking, historia, jogando, pausa, fase_ok, game_over, vitoria
"""

import asyncio
import math
import random

import pygame

import ranking
from audio import Audio
from cenario import Cenario
from config import (ALTURA, AMARELO, BONUS_POR_APARADA_EXTRA, BONUS_POR_VIDA,
                    BRANCO, CINZA, FASES, FINAL_HISTORIA, FPS, INVENCIVEL_SEG,
                    LARANJA, LARGURA, LIMITE_CHAO, LIMITE_TOPO,
                    PONTOS_APARAR_LINHA, PONTOS_APARAR_PIPA,
                    PONTOS_POR_SEGUNDO_ALTO, PONTOS_POR_SEGUNDO_BASE, TITULO,
                    VERDE, VERMELHO, VIDAS_INICIAIS, VIDAS_MAX)
from entidades import (Carretel, Particula, PipaCerol, PipaJogador, PipaVoada,
                       TextoFlutuante, TorreFios, Urubu, desenhar_pipa)
from utilitarios import escrever, quebrar_texto

OPCOES_MENU = ["Jogar", "Como jogar", "Ranking", "Sair"]

# tipo de elemento -> (classe, é obstáculo?)
TIPOS_SPAWN = {
    "torre": (TorreFios, True),
    "urubu": (Urubu, True),
    "cerol": (PipaCerol, True),
    "voada": (PipaVoada, False),
    "carretel": (Carretel, False),
}

COMO_JOGAR = [
    "SETAS ou W A S D: mexer a pipa",
    "Apare pipas voadas encostando nelas com a PIPA (+50) ou com a LINHA (+75)",
    "Voar mais alto dá mais pontos por segundo, mas tem mais urubu lá em cima",
    "Perde uma pipa quem encosta em fio, urubu ou pipa com cerol",
    "Pipa com cerol que encostar na sua linha, perto da pipa, também corta. Passe por baixo!",
    "Carretel de linha = uma pipa extra",
    "Para passar de fase: chegar ao fim do tempo e bater a meta de pipas aparadas",
    "P ou ESC: pausar      M: ligar/desligar o som",
]


class Jogo:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption(TITULO)
        self.tela = pygame.display.set_mode((LARGURA, ALTURA))
        self.relogio = pygame.time.Clock()
        self.audio = Audio()
        self.rodando = True
        self.tempo = 0.0  # relógio geral, usado nas animações

        self.estado = "menu"
        self.opcao_menu = 0
        self.cenario = Cenario(FASES[0])
        self.pipa = PipaJogador()

        self.indice_fase = 0
        self.pontos = 0.0
        self.vidas = VIDAS_INICIAIS
        self.paginas, self.pagina, self.depois_historia = [], 0, None
        self.mensagem_fim = ""
        self.posicao_ranking = None
        self.bonus_fase = 0
        self._limpar_fase()

    # =============================================================== laço
    async def executar(self):
        """Laço principal. É 'async' para o jogo também rodar no navegador
        (pygbag): o 'await asyncio.sleep(0)' devolve o controle ao navegador
        a cada frame. No computador funciona igual."""
        while self.rodando:
            dt = min(self.relogio.tick(FPS) / 1000, 1 / 20)
            for evento in pygame.event.get():
                self.tratar_evento(evento)
            self.atualizar(dt)
            self.desenhar()
            pygame.display.flip()
            await asyncio.sleep(0)
        pygame.quit()

    # =============================================================== fluxo
    def _limpar_fase(self):
        self.obstaculos, self.coletaveis = [], []
        self.particulas, self.textos = [], []
        self.aparadas = 0
        self.tempo_restante = 0.0
        self.vento = 0.0
        self.rajada_tempo, self.rajada_direcao = 0.0, 0
        self.aviso, self.aviso_tempo = "", 0.0
        self.temporizadores = {}

    def novo_jogo(self):
        self.indice_fase = 0
        self.pontos = 0.0
        self.vidas = VIDAS_INICIAIS
        self.mostrar_historia(FASES[0]["historia"], self.iniciar_fase)

    def mostrar_historia(self, paginas, depois):
        self.paginas, self.pagina, self.depois_historia = paginas, 0, depois
        self.estado = "historia"

    def iniciar_fase(self):
        fase = FASES[self.indice_fase]
        self.cenario = Cenario(fase)
        self.pipa.reiniciar()
        self._limpar_fase()
        self.tempo_restante = float(fase["tempo"])
        # os primeiros elementos aparecem depois de um respiro de 1,5 a 3 s
        for tipo in TIPOS_SPAWN:
            if fase[tipo] > 0:
                self.temporizadores[tipo] = random.uniform(1.5, 3.0)
        if fase["rajada"] > 0:
            self.temporizadores["rajada"] = fase["rajada"]
        self.pontos_inicio_fase = self.pontos
        self.vidas_inicio_fase = self.vidas
        self.avisar(fase["nome"].upper())
        self.estado = "jogando"

    def concluir_fase(self):
        fase = FASES[self.indice_fase]
        extra = max(0, self.aparadas - fase["meta"])
        self.bonus_fase = self.vidas * BONUS_POR_VIDA + extra * BONUS_POR_APARADA_EXTRA
        self.pontos += self.bonus_fase
        self.vidas = min(VIDAS_MAX, self.vidas + 1)
        self.audio.tocar("fase")
        self.estado = "fase_ok"

    def proxima_fase(self):
        if self.indice_fase + 1 >= len(FASES):
            self.mostrar_historia(FINAL_HISTORIA, self.vencer)
        else:
            self.indice_fase += 1
            self.mostrar_historia(FASES[self.indice_fase]["historia"], self.iniciar_fase)

    def vencer(self):
        self.posicao_ranking = ranking.registrar(self.pontos, len(FASES), True)
        self.estado = "vitoria"

    def fim_de_jogo(self, motivo):
        self.mensagem_fim = motivo
        self.posicao_ranking = ranking.registrar(self.pontos, self.indice_fase + 1, False)
        self.audio.tocar("perdeu")
        self.estado = "game_over"

    def tentar_de_novo(self):
        self.pontos = self.pontos_inicio_fase
        self.vidas = max(VIDAS_INICIAIS, self.vidas_inicio_fase)
        self.iniciar_fase()

    def avisar(self, texto, duracao=2.0):
        self.aviso, self.aviso_tempo = texto, duracao

    # =============================================================== eventos
    def tratar_evento(self, evento):
        if evento.type == pygame.QUIT:
            self.rodando = False
            return
        if evento.type != pygame.KEYDOWN:
            return
        tecla = evento.key
        confirmar = tecla in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE)

        if tecla == pygame.K_m:
            self.audio.alternar()
            return

        if self.estado == "menu":
            if tecla in (pygame.K_UP, pygame.K_w):
                self.opcao_menu = (self.opcao_menu - 1) % len(OPCOES_MENU)
                self.audio.tocar("menu")
            elif tecla in (pygame.K_DOWN, pygame.K_s):
                self.opcao_menu = (self.opcao_menu + 1) % len(OPCOES_MENU)
                self.audio.tocar("menu")
            elif confirmar:
                escolha = OPCOES_MENU[self.opcao_menu]
                if escolha == "Jogar":
                    self.novo_jogo()
                elif escolha == "Como jogar":
                    self.estado = "como_jogar"
                elif escolha == "Ranking":
                    self.estado = "ranking"
                else:
                    self.rodando = False
            elif tecla == pygame.K_ESCAPE:
                self.rodando = False

        elif self.estado in ("como_jogar", "ranking"):
            if confirmar or tecla == pygame.K_ESCAPE:
                self.estado = "menu"

        elif self.estado == "historia":
            if confirmar:
                self.pagina += 1
                if self.pagina >= len(self.paginas):
                    self.depois_historia()
            elif tecla == pygame.K_ESCAPE:  # pular a história
                self.depois_historia()

        elif self.estado == "jogando":
            if tecla in (pygame.K_p, pygame.K_ESCAPE):
                self.estado = "pausa"

        elif self.estado == "pausa":
            if tecla in (pygame.K_p, pygame.K_ESCAPE) or confirmar:
                self.estado = "jogando"
            elif tecla == pygame.K_q:
                self.estado = "menu"

        elif self.estado == "fase_ok":
            if confirmar:
                self.proxima_fase()

        elif self.estado == "game_over":
            if confirmar:
                self.tentar_de_novo()
            elif tecla == pygame.K_ESCAPE:
                self.estado = "menu"

        elif self.estado == "vitoria":
            if confirmar or tecla == pygame.K_ESCAPE:
                self.estado = "menu"

    # =============================================================== atualização
    def atualizar(self, dt):
        self.tempo += dt
        if self.estado == "jogando":
            self.atualizar_jogando(dt)
        elif self.estado in ("menu", "como_jogar", "ranking"):
            self.cenario.atualizar(dt, 40)

    def ler_controles(self):
        teclas = pygame.key.get_pressed()
        x = (teclas[pygame.K_RIGHT] or teclas[pygame.K_d]) - (teclas[pygame.K_LEFT] or teclas[pygame.K_a])
        y = (teclas[pygame.K_DOWN] or teclas[pygame.K_s]) - (teclas[pygame.K_UP] or teclas[pygame.K_w])
        return x, y

    def atualizar_jogando(self, dt, controles=None):
        fase = FASES[self.indice_fase]
        velocidade = fase["velocidade"]
        entrada_x, entrada_y = controles if controles else self.ler_controles()

        self._atualizar_vento(dt, fase)
        self.pipa.atualizar(dt, entrada_x, entrada_y, self.vento, fase["peso"])
        self.cenario.atualizar(dt, velocidade)
        self._criar_elementos(dt, fase)

        for elemento in self.obstaculos + self.coletaveis:
            elemento.atualizar(dt, velocidade, self.tempo)
        for efeito in self.particulas + self.textos:
            efeito.atualizar(dt)

        self._verificar_colisoes()

        # pontos por tempo no ar: quanto mais alto, mais pontos
        altura = self.pipa.altura_normalizada()
        self.pontos += dt * (PONTOS_POR_SEGUNDO_BASE + PONTOS_POR_SEGUNDO_ALTO * altura)
        self.tempo_restante -= dt
        self.aviso_tempo = max(0.0, self.aviso_tempo - dt)

        # tira da lista o que já saiu da tela ou terminou
        self.obstaculos = [o for o in self.obstaculos if o.vivo]
        self.coletaveis = [c for c in self.coletaveis if c.vivo]
        self.particulas = [p for p in self.particulas if p.vivo]
        self.textos = [t for t in self.textos if t.vivo]

        if self.vidas <= 0:
            self.fim_de_jogo("Ficou sem pipas!")
        elif self.tempo_restante <= 0:
            self.tempo_restante = 0
            if self.aparadas >= fase["meta"]:
                self.concluir_fase()
            else:
                falta = fase["meta"] - self.aparadas
                self.fim_de_jogo(f"O tempo acabou e faltou aparar {falta} pipa(s).")

    def _atualizar_vento(self, dt, fase):
        if "rajada" in self.temporizadores:
            self.temporizadores["rajada"] -= dt
            if self.temporizadores["rajada"] <= 0:
                self.temporizadores["rajada"] = fase["rajada"] * random.uniform(0.7, 1.3)
                self.rajada_direcao = random.choice((-1, 1))
                self.rajada_tempo = 2.5
                self.avisar("RAJADA DE VENTO!", 1.5)
                self.audio.tocar("vento")
        if self.rajada_tempo > 0:
            self.rajada_tempo -= dt
            self.vento = self.rajada_direcao * 3.5
        else:
            self.vento = math.sin(self.tempo * 0.5) * 0.4  # brisa leve

    def _criar_elementos(self, dt, fase):
        for tipo, (classe, obstaculo) in TIPOS_SPAWN.items():
            if tipo not in self.temporizadores:
                continue
            self.temporizadores[tipo] -= dt
            if self.temporizadores[tipo] <= 0:
                self.temporizadores[tipo] = fase[tipo] * random.uniform(0.6, 1.4)
                (self.obstaculos if obstaculo else self.coletaveis).append(classe())

    def _verificar_colisoes(self):
        pipa = self.pipa
        linha = pipa.pontos_linha()

        if pipa.invencivel <= 0:
            for o in self.obstaculos:
                if o.colide_com_pipa(pipa):
                    nomes = {TorreFios: "Enroscou no fio!", Urubu: "Urubu!",
                             PipaCerol: "Cortaram sua pipa!"}
                    self.perder_pipa(nomes[type(o)])
                    break
                if isinstance(o, PipaCerol) and o.corta_linha(linha):
                    self.perder_pipa("Cortaram sua linha!")
                    break

        for c in self.coletaveis:
            if isinstance(c, Carretel):
                if c.tocou_pipa(pipa):
                    c.vivo = False
                    self.vidas = min(VIDAS_MAX, self.vidas + 1)
                    self.textos.append(TextoFlutuante(c.x, c.y, "+1 pipa", VERDE))
                    self.audio.tocar("carretel")
            elif c.tocou_pipa(pipa):
                self.aparar(c, PONTOS_APARAR_PIPA, "Aparou!")
            elif c.tocou_linha(linha):
                self.aparar(c, PONTOS_APARAR_LINHA, "Na linha!")

    def aparar(self, pipa_voada, pontos, texto):
        pipa_voada.vivo = False
        self.aparadas += 1
        self.pontos += pontos
        self.textos.append(TextoFlutuante(pipa_voada.x, pipa_voada.y,
                                          f"{texto} +{pontos}", AMARELO))
        for _ in range(12):
            self.particulas.append(Particula(pipa_voada.x, pipa_voada.y, pipa_voada.cor1))
        self.audio.tocar("aparar")

    def perder_pipa(self, motivo):
        self.vidas -= 1
        self.pipa.invencivel = INVENCIVEL_SEG
        self.textos.append(TextoFlutuante(self.pipa.x, self.pipa.y - 20, motivo, VERMELHO))
        for _ in range(20):
            self.particulas.append(Particula(self.pipa.x, self.pipa.y, self.pipa.cor1))
        self.audio.tocar("perdeu")

    # =============================================================== desenho
    def desenhar(self):
        tela = self.tela
        if self.estado in ("menu", "como_jogar", "ranking"):
            self.cenario.desenhar_fundo(tela)
            self.cenario.desenhar_frente(tela, self.tempo)
            {"menu": self.desenhar_menu, "como_jogar": self.desenhar_como_jogar,
             "ranking": self.desenhar_ranking}[self.estado]()
            return

        self.desenhar_partida()
        if self.estado == "historia":
            self.desenhar_historia()
        elif self.estado == "pausa":
            self.caixa_central("PAUSA", ["P ou ESC: continuar", "Q: voltar ao menu"])
        elif self.estado == "fase_ok":
            fase = FASES[self.indice_fase]
            self.caixa_central("FASE CONCLUÍDA!", [
                fase["nome"],
                f"Pipas aparadas: {self.aparadas} (meta {fase['meta']})",
                f"Bônus: +{self.bonus_fase}",
                f"Pontuação: {int(self.pontos)}",
                "Você ganhou uma pipa extra.",
                "ENTER para continuar",
            ], AMARELO)
        elif self.estado == "game_over":
            linhas = [self.mensagem_fim, f"Pontuação: {int(self.pontos)}"]
            if self.posicao_ranking:
                linhas.append(f"Entrou no ranking em {self.posicao_ranking}º lugar!")
            linhas += ["ENTER: tentar a fase de novo", "ESC: menu"]
            self.caixa_central("FIM DE JOGO", linhas, VERMELHO)
        elif self.estado == "vitoria":
            linhas = ["Tico é o campeão do Festival de Pipas!",
                      f"Pontuação final: {int(self.pontos)}"]
            if self.posicao_ranking:
                linhas.append(f"Entrou no ranking em {self.posicao_ranking}º lugar!")
            linhas.append("ENTER: voltar ao menu")
            self.caixa_central("VOCÊ VENCEU!", linhas, AMARELO)

    def desenhar_partida(self):
        tela = self.tela
        self.cenario.desenhar_fundo(tela)
        for o in self.obstaculos:
            o.desenhar(tela, self.tempo)
        for c in self.coletaveis:
            c.desenhar(tela, self.tempo)
        if self.estado != "historia" or self.tempo_restante > 0:
            self.pipa.desenhar(tela, self.tempo)
        for p in self.particulas:
            p.desenhar(tela)
        self.cenario.desenhar_frente(tela, self.tempo)
        for t in self.textos:
            escrever(tela, t.texto, 28, t.cor, centro=(int(t.x), int(t.y)))
        if self.estado != "historia":
            self.desenhar_hud()

    def desenhar_hud(self):
        tela = self.tela
        fase = FASES[self.indice_fase]
        faixa = pygame.Surface((LARGURA, 40), pygame.SRCALPHA)
        faixa.fill((0, 0, 0, 110))
        tela.blit(faixa, (0, 0))

        escrever(tela, f"Pontos: {int(self.pontos)}", 30, BRANCO, topo_esquerda=(12, 10))
        cor_tempo = VERMELHO if self.tempo_restante < 10 else BRANCO
        minutos, segundos = divmod(int(math.ceil(self.tempo_restante)), 60)
        escrever(tela, f"{minutos}:{segundos:02d}", 34, cor_tempo, centro=(LARGURA // 2, 20))
        cor_meta = VERDE if self.aparadas >= fase["meta"] else BRANCO
        escrever(tela, f"Aparadas: {self.aparadas}/{fase['meta']}", 30, cor_meta,
                 topo_esquerda=(LARGURA // 2 + 70, 10))
        for i in range(self.vidas):  # pipinhas = vidas
            desenhar_pipa(tela, LARGURA - 24 - i * 26, 20, self.pipa.cor1,
                          self.pipa.cor2, 0, 0.6)
        escrever(tela, f"Fase {self.indice_fase + 1}: {fase['nome']}", 22, BRANCO,
                 topo_esquerda=(190, 13))

        # medidor de altura (lado direito)
        x, topo, base = LARGURA - 16, LIMITE_TOPO + 20, LIMITE_CHAO
        pygame.draw.line(tela, (255, 255, 255), (x, topo), (x, base), 3)
        y = base - (base - topo) * self.pipa.altura_normalizada()
        pygame.draw.circle(tela, AMARELO, (x, int(y)), 6)
        escrever(tela, "alto", 18, BRANCO, centro=(x - 4, topo - 10))

        # rajada: setas indicando a direção do vento
        if self.rajada_tempo > 0:
            seta = ">>>" if self.rajada_direcao > 0 else "<<<"
            escrever(tela, f"vento {seta}", 30, (200, 230, 255), centro=(LARGURA // 2, 62))

        if self.aviso_tempo > 0:
            escrever(tela, self.aviso, 54, AMARELO, centro=(LARGURA // 2, ALTURA // 2 - 80))

    # ----------------------------------------------------------- telas
    def escurecer(self, alfa=150):
        camada = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
        camada.fill((0, 0, 0, alfa))
        self.tela.blit(camada, (0, 0))

    def caixa_central(self, titulo, linhas, cor_titulo=BRANCO):
        self.escurecer()
        escrever(self.tela, titulo, 64, cor_titulo, centro=(LARGURA // 2, 150))
        for i, linha in enumerate(linhas):
            escrever(self.tela, linha, 32, BRANCO, centro=(LARGURA // 2, 220 + i * 38))

    def desenhar_menu(self):
        tela = self.tela
        # pipa de demonstração voando no menu
        x = 560 + math.sin(self.tempo * 0.8) * 120
        y = 170 + math.sin(self.tempo * 1.3) * 40
        desenhar_pipa(tela, x, y, self.pipa.cor1, self.pipa.cor2,
                      math.sin(self.tempo * 2) * 15, 1.6)

        escrever(tela, "PIPA NO CÉU", 96, AMARELO, centro=(LARGURA // 2, 110))
        escrever(tela, "Apare as pipas, fuja do cerol, ganhe o Festival", 30,
                 BRANCO, centro=(LARGURA // 2, 170))
        for i, opcao in enumerate(OPCOES_MENU):
            selecionada = i == self.opcao_menu
            texto = f"> {opcao} <" if selecionada else opcao
            escrever(tela, texto, 46 if selecionada else 38,
                     LARANJA if selecionada else BRANCO,
                     centro=(LARGURA // 2 + 60, 260 + i * 52))
        escrever(tela, "Setas para escolher, ENTER para confirmar, M liga/desliga o som",
                 22, BRANCO, centro=(LARGURA // 2 + 60, ALTURA - 20))

    def desenhar_como_jogar(self):
        self.escurecer(170)
        escrever(self.tela, "COMO JOGAR", 64, AMARELO, centro=(LARGURA // 2, 60))
        for i, linha in enumerate(COMO_JOGAR):
            escrever(self.tela, linha, 27, BRANCO, topo_esquerda=(70, 120 + i * 42))
        escrever(self.tela, "ENTER ou ESC para voltar", 26, CINZA,
                 centro=(LARGURA // 2, ALTURA - 30))

    def desenhar_ranking(self):
        self.escurecer(170)
        escrever(self.tela, "RANKING", 64, AMARELO, centro=(LARGURA // 2, 70))
        lista = ranking.carregar()
        if not lista:
            escrever(self.tela, "Ninguém jogou ainda. Seja o primeiro!", 32, BRANCO,
                     centro=(LARGURA // 2, 220))
        for i, item in enumerate(lista):
            situacao = "campeão" if item.get("venceu") else f"parou na fase {item.get('fase', '?')}"
            linha = f"{i + 1}º   {item['pontos']:>6} pts   {situacao}   {item.get('data', '')}"
            escrever(self.tela, linha, 32, BRANCO, centro=(LARGURA // 2, 150 + i * 50))
        escrever(self.tela, "ENTER ou ESC para voltar", 26, CINZA,
                 centro=(LARGURA // 2, ALTURA - 30))

    def desenhar_historia(self):
        self.escurecer(185)
        texto = self.paginas[self.pagina]
        linhas = quebrar_texto(texto, 36, LARGURA - 200)
        inicio = ALTURA // 2 - len(linhas) * 22
        for i, linha in enumerate(linhas):
            cor = AMARELO if linha.startswith("FASE") else BRANCO
            escrever(self.tela, linha, 36, cor, centro=(LARGURA // 2, inicio + i * 44))
        escrever(self.tela, f"ENTER para continuar ({self.pagina + 1}/{len(self.paginas)})"
                 "   ESC para pular", 24, CINZA, centro=(LARGURA // 2, ALTURA - 40))
