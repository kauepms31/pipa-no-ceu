# Pipa no Céu

Jogo 2D de ação em Python + pygame-ce. Você é o Tico, um garoto que solta
pipa na laje do morro e quer ganhar o Festival de Pipas do Bairro aparando o
máximo de pipas voadas, sem ser cortado pela turma do Zé Cerol.

## 1. Identificação

| | |
|---|---|
| **Jogo** | Pipa no Céu |
| **Disciplina** | Usabilidade, desenvolvimento web, mobile e jogos (USJT) |
| **Atividade** | A3 – Desenvolvimento de um Jogo |
| **Professora** | Patrícia Vitorino Gomes |
| **Grupo** | G27 |

| Integrante | RA |
|---|---|
| Flavio Henrique Da Silva Jesuino | 824213020 |
| Guilherme Rodrigues | 824151478 |
| Kauê Pinheiro Marques da Silva | 823123337 |

## 2. Descrição

Pipa no Céu é um jogo de ação com rolagem lateral. O jogador controla uma
pipa presa por uma linha à mão do Tico, que está parado na laje. O céu passa
da direita para a esquerda trazendo pipas voadas para aparar e perigos para
desviar. São três fases, com tempo, meta e dificuldade crescentes.

**Premissa da história:** Tico tem 13 anos e solta pipa todo domingo na laje,
com a pipa que ele mesmo faz. Este ano vai ter o Festival de Pipas do Bairro, e
quem aparar mais pipas leva o Carretel de Ouro. Nas férias de julho aparece o
Zé Cerol com a turma dele, usando linha cortante. O jogo deixa claro que
**cerol é crime e machuca pessoas de verdade**: só o vilão usa, e o Tico vence
sem ele.

A história aparece em cartões de texto antes de cada fase e num final depois
da vitória.

## 3. Como rodar

**Pré-requisitos:** Python 3.10 ou mais novo e o `pip`.
No Windows, marque **"Add Python to PATH"** ao instalar o Python.

```bash
# 1. entrar na pasta do jogo
cd pipa_no_ceu

# 2. (opcional) criar um ambiente virtual
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Linux / macOS

# 3. instalar as dependências
pip install -r requirements.txt

# 4. jogar
python main.py
```

O jogo abre numa janela de 960x540. O ranking fica salvo em `ranking.json`,
criado sozinho na primeira partida.

### Versão para navegador (extra)

Para jogar sem instalar nada (no notebook do professor, no celular ou no
projetor), fizemos também uma versão web do mesmo jogo, em HTML5 Canvas e
JavaScript, sem bibliotecas. Ela fica em `web/index.html` (um arquivo só) e tem
as mesmas regras, fases e pontuação da versão em Python. Além do teclado, dá
para controlar a pipa clicando e arrastando com o mouse ou com o dedo.

Para abrir, basta dar dois cliques em `web/index.html`, ou acessar o link
publicado na Vercel.

## 4. Controles

| Tecla | Ação |
|---|---|
| Setas ou W A S D | Mexer a pipa |
| Enter ou Espaço | Confirmar no menu / avançar os textos da história |
| Esc (na história) | Pular a história |
| P ou Esc | Pausar / continuar |
| Q (na pausa) | Voltar ao menu |
| M | Ligar ou desligar o som |

Os controles também aparecem dentro do jogo, na tela "Como jogar".

## 5. Regras

**Objetivo:** em cada fase, chegar ao fim do tempo tendo aparado a quantidade
mínima de pipas voadas (a meta). Vencendo as três fases, Tico ganha o Festival.

- **Aparar:** encostar numa pipa voada com a sua pipa ou com a sua linha.
- **Altura:** quanto mais alto a pipa voa, mais pontos por segundo. Lá em cima
  tem mais urubu.
- **Vidas:** você começa com 3 pipas (máximo 5). Ao perder uma, a pipa pisca
  por 2,5 s e não pode ser atingida de novo nesse tempo.
- **Como perder:** ficar sem pipas, ou o tempo acabar sem bater a meta.
  Na tela de derrota dá para tentar a mesma fase de novo.

**Perigos**

| Perigo | Comportamento |
|---|---|
| Fios do poste | Dois postes com três fios entre eles. Encostar a pipa = perde uma pipa. |
| Urubu | Voa em onda, mais rápido que o cenário. Encostar = perde uma pipa. |
| Pipa com cerol | Aparece da fase 2 em diante. Corta se encostar na sua pipa **ou na parte de cima da sua linha**. Para escapar, passe por baixo dela. |
| Rajada de vento | Fases 2 e 3. Um aviso aparece e a pipa é empurrada para um lado por 2,5 s. |
| Chuva | Fase 3. A pipa fica pesada e responde mais devagar. |

**Coletáveis**

| Item | Efeito |
|---|---|
| Pipa voada | Conta para a meta e dá pontos |
| Carretel de linha | +1 pipa (vida), até 5 |

**Fases**

| Fase | Nome | Tempo | Meta | Novidades |
|---|---|---|---|---|
| 1 | Domingo na Laje | 60 s | 4 pipas | Urubus e fios |
| 2 | Férias de Julho | 70 s | 7 pipas | Pipas com cerol, rajadas e carretel |
| 3 | Festival do Bairro | 80 s | 10 pipas | Chuva e cenário mais rápido |

**Pontuação**

| Ação | Pontos |
|---|---|
| Aparar pipa voada com a pipa | +50 |
| Aparar pipa voada com a linha | +75 |
| Cada segundo voando | +10 (baixo) até +50 (no topo) |
| Fim de fase: cada pipa que sobrou | +100 |
| Fim de fase: cada pipa aparada além da meta | +30 |

Ao concluir uma fase o jogador ganha uma pipa extra. As 5 melhores pontuações
ficam salvas no ranking.

## 6. Divisão de tarefas

| Integrante | Responsabilidade | Arquivos principais |
|---|---|---|
| Kauê Pinheiro Marques da Silva | Laço principal, telas (estados), fases, regras, pontuação e HUD | `jogo.py`, `config.py`, `main.py` |
| Flavio Henrique Da Silva Jesuino | Pipa do jogador, física, obstáculos, coletáveis e colisões | `entidades.py`, `utilitarios.py` |
| Guilherme Rodrigues | Cenário, efeitos sonoros, ranking, história e documentação | `cenario.py`, `audio.py`, `ranking.py`, `README.md`, `docs/` |

## 7. Créditos

O jogo não usa nenhuma imagem nem som de terceiros.

| Elemento | Autor | Licença |
|---|---|---|
| Pipas, Tico, urubus, postes, carretel e efeitos | Desenhados pelo grupo em código com `pygame.draw` (`entidades.py`, `cenario.py`) | Do grupo |
| Céu, nuvens, casas do morro e chuva | Gerados pelo grupo em tempo de execução (`cenario.py`) | Do grupo |
| Efeitos sonoros | Sintetizados pelo grupo em código (`audio.py`) | Do grupo |
| Fonte | Fonte padrão que vem com o pygame-ce (`freesansbold.ttf`, GNU FreeFont) | GPL com exceção para fontes |

## 8. Tecnologia

- **Linguagem:** Python 3
- **Biblioteca:** [pygame-ce](https://pyga.me/)
- **Bibliotecas padrão usadas:** `json` e `datetime` (ranking), `math` e
  `random` (movimento e sorteios), `array` (sons), `asyncio` (laço principal)
- **Versão web (extra):** HTML5 Canvas + JavaScript, sem bibliotecas, com a
  mesma lógica da versão em Python

Detalhes técnicos:

- **Tudo é desenhado por código**, sem nenhum arquivo de imagem ou som.
- **A linha da pipa é uma curva de Bézier quadrática** que "embarriga" com o
  peso. Os mesmos pontos são usados para desenhar a linha e para as colisões
  (aparar pipa com a linha e ser cortado pelo cerol).
- **Física simples:** aceleração pelas teclas, atrito, uma leve gravidade e a
  força do vento.
- **Colisões** por distância entre círculos e entre ponto e segmento.
- **Máquina de estados** controla as telas: menu, como jogar, ranking,
  história, jogando, pausa, fase concluída, fim de jogo e vitória.
- **Dificuldade configurável:** cada fase é um dicionário em `config.py`.
- **Cenário com parallax:** duas camadas de casas rolam em velocidades
  diferentes para dar profundidade.

### Organização das pastas

```
pipa_no_ceu/
├── main.py          ponto de entrada
├── requirements.txt
├── config.py        tela, pontuação, cores e as 3 fases (com a história)
├── jogo.py          laço principal, estados, regras, colisões e HUD
├── entidades.py     pipa do jogador, fios, urubu, pipa com cerol, pipa voada, carretel, efeitos
├── cenario.py       céu, nuvens, casas do morro, laje do Tico e chuva
├── audio.py         efeitos sonoros gerados por código
├── ranking.py       salvar e carregar o ranking (JSON)
├── utilitarios.py   geometria de colisão, curva de Bézier e texto
├── web/
│   └── index.html   versão para navegador e celular
└── docs/
    ├── diagramas.md diagramas UML (classes, estados, casos de uso e sequência)
    └── capturas/    imagens do jogo
```

Os diagramas estão em [`docs/diagramas.md`](docs/diagramas.md) e aparecem
desenhados direto no GitHub.

## 9. Capturas de tela

| | |
|---|---|
| ![Menu](docs/capturas/01_menu.png) | ![História](docs/capturas/02_historia.png) |
| Menu principal | Cartão de história antes da fase |
| ![Fase 1](docs/capturas/03_fase1.png) | ![Fase 2](docs/capturas/04_fase2.png) |
| Domingo na Laje | Férias de Julho, com pipa com cerol |
| ![Fase 3](docs/capturas/05_fase3.png) | ![Fim](docs/capturas/06_fim.png) |
| Festival do Bairro, com chuva | Tela de fim com pontuação |

## 10. Uso de IA

| O que a IA fez | O que veio do grupo |
|---|---|
| O Claude (Anthropic) escreveu a maior parte do código e dos textos de documentação, a partir das decisões do grupo. | A escolha do tema e da ideia do jogo, a revisão do código gerado, os testes jogando e o balanceamento final. |

Revisar e entender o código gerado por IA fez parte do trabalho: cada
integrante é responsável por explicar os arquivos da sua parte (seção 6).
