"""Configurações gerais do jogo Pipa no Céu.

Tudo que é "número mágico" (tamanho da tela, velocidades, dificuldade
de cada fase) fica aqui, para facilitar o balanceamento.
"""

# ---------------------------------------------------------------- tela
LARGURA = 960
ALTURA = 540
FPS = 60
TITULO = "Pipa no Céu"

# ---------------------------------------------------------------- jogador
# Ponto da mão do Tico, de onde sai a linha da pipa.
ANCORA = (128, ALTURA - 122)

# Área onde a pipa pode voar.
LIMITE_TOPO = 40
LIMITE_CHAO = ALTURA - 175
LIMITE_ESQUERDA = ANCORA[0] + 70
LIMITE_DIREITA = LARGURA - 30

VIDAS_INICIAIS = 3
VIDAS_MAX = 5
INVENCIVEL_SEG = 2.5  # tempo piscando depois de perder uma pipa

# ---------------------------------------------------------------- pontuação
PONTOS_APARAR_PIPA = 50      # pegou pipa voada com a própria pipa
PONTOS_APARAR_LINHA = 75     # pegou pipa voada com a linha (mais difícil)
PONTOS_POR_SEGUNDO_BASE = 10  # pontos por segundo voando baixo
PONTOS_POR_SEGUNDO_ALTO = 40  # pontos por segundo extras voando lá no alto
BONUS_POR_VIDA = 100          # bônus no fim da fase por pipa que sobrou
BONUS_POR_APARADA_EXTRA = 30  # bônus por pipa aparada além da meta

ARQUIVO_RANKING = "ranking.json"
TAMANHO_RANKING = 5

# ---------------------------------------------------------------- cores
BRANCO = (255, 255, 255)
PRETO = (20, 20, 24)
CINZA = (120, 120, 130)
AMARELO = (255, 210, 60)
VERMELHO = (220, 50, 50)
VERDE = (70, 190, 90)
AZUL_ESCURO = (25, 40, 80)
LARANJA = (245, 140, 40)

CORES_PIPAS = [
    ((230, 50, 60), (250, 220, 60)),
    ((40, 120, 220), (255, 255, 255)),
    ((40, 170, 80), (250, 220, 60)),
    ((150, 60, 190), (255, 140, 200)),
    ((250, 130, 30), (30, 30, 30)),
]

# ---------------------------------------------------------------- fases
# Os valores de "urubu", "torre", "cerol", "voada", "carretel" e "rajada"
# são o intervalo MÉDIO, em segundos, entre um aparecimento e outro.
# 0 desliga aquele elemento na fase.
FASES = [
    {
        "nome": "Domingo na Laje",
        "tempo": 60,
        "meta": 4,
        "velocidade": 110,
        "urubu": 3.5,
        "torre": 7.0,
        "cerol": 0,
        "voada": 4.0,
        "carretel": 0,
        "rajada": 0,
        "chuva": False,
        "peso": 1.0,
        "ceu": ((95, 170, 240), (205, 235, 255)),
        "cidade": (150, 125, 115),
        "historia": [
            "Tico tem 13 anos e mora numa casa com laje no alto do morro.",
            "Todo domingo ele sobe na laje com a pipa que ele mesmo fez:"
            " papel de seda, vareta de bambu e muita rabiola.",
            "Este ano vai ter o Festival de Pipas do Bairro. Quem aparar mais"
            " pipas leva o Carretel de Ouro e o respeito da quebrada.",
            "FASE 1 - DOMINGO NA LAJE\nApare 4 pipas voadas.\n"
            "Cuidado com os urubus e com os fios dos postes!",
        ],
    },
    {
        "nome": "Férias de Julho",
        "tempo": 70,
        "meta": 7,
        "velocidade": 135,
        "urubu": 3.6,
        "torre": 6.5,
        "cerol": 7.0,
        "voada": 3.5,
        "carretel": 22.0,
        "rajada": 9.0,
        "chuva": False,
        "peso": 1.0,
        "ceu": ((60, 140, 225), (190, 225, 250)),
        "cidade": (140, 115, 110),
        "historia": [
            "Chegaram as férias de julho e o céu do bairro ficou lotado.",
            "Apareceram o Zé Cerol e a turma dele, com linha cortante."
            " Cerol é crime e machuca gente de verdade. Aqui no jogo,"
            " é coisa de vilão.",
            "Se a pipa deles encostar na sua linha ou na sua pipa, você"
            " perde a pipa. Dica: passe por BAIXO da pipa deles!",
            "FASE 2 - FÉRIAS DE JULHO\nApare 7 pipas voadas.\n"
            "Atenção às rajadas de vento. Carretéis dão uma pipa extra.",
        ],
    },
    {
        "nome": "Festival do Bairro",
        "tempo": 80,
        "meta": 10,
        "velocidade": 160,
        "urubu": 3.2,
        "torre": 6.0,
        "cerol": 6.5,
        "voada": 3.0,
        "carretel": 18.0,
        "rajada": 7.0,
        "chuva": True,
        "peso": 0.8,
        "ceu": ((70, 70, 120), (240, 150, 110)),
        "cidade": (95, 80, 90),
        "historia": [
            "Dia do Festival. Fim de tarde e nuvem carregada no horizonte.",
            "A chuva deixa a pipa pesada e mais difícil de controlar.",
            "FASE 3 - FESTIVAL DO BAIRRO\nApare 10 pipas voadas e mostre"
            " quem manda no céu!",
        ],
    },
]

FINAL_HISTORIA = [
    "O céu escureceu, a chuva passou e o placar do Festival saiu.",
    "Tico aparou mais pipas que todo mundo, sem usar cerol nenhum.",
    "O Carretel de Ouro agora fica pendurado na parede do quarto dele.",
]
