# Diagramas do Pipa no Céu

Os diagramas estão em Mermaid, que o GitHub desenha direto nesta página.

## 1. Casos de uso

```mermaid
flowchart LR
    J([Jogador])
    J --> UC1[Iniciar partida]
    J --> UC2[Ler como jogar]
    J --> UC3[Ver ranking]
    J --> UC4[Controlar a pipa]
    J --> UC5[Pausar e continuar]
    J --> UC6[Ligar ou desligar o som]
    J --> UC7[Tentar a fase de novo]
    UC1 --> UC8[Ler a história da fase]
    UC4 --> UC9[Aparar pipa voada]
    UC4 --> UC10[Pegar carretel]
    UC4 --> UC11[Desviar de fio, urubu e cerol]
```

## 2. Estados do jogo (telas)

```mermaid
stateDiagram-v2
    [*] --> menu
    menu --> como_jogar: Como jogar
    como_jogar --> menu: Enter / Esc
    menu --> ranking: Ranking
    ranking --> menu: Enter / Esc
    menu --> historia: Jogar
    historia --> jogando: fim dos cartões
    jogando --> pausa: P / Esc
    pausa --> jogando: P / Esc
    pausa --> menu: Q
    jogando --> fase_ok: tempo acabou e meta batida
    jogando --> game_over: sem pipas ou meta não batida
    fase_ok --> historia: próxima fase
    fase_ok --> historia: final (depois da fase 3)
    historia --> vitoria: fim da história final
    game_over --> jogando: Enter (tentar de novo)
    game_over --> menu: Esc
    vitoria --> menu: Enter
    menu --> [*]: Sair
```

## 3. Classes

```mermaid
classDiagram
    class Jogo {
        estado
        indice_fase
        pontos
        vidas
        aparadas
        tempo_restante
        executar()
        tratar_evento(evento)
        atualizar(dt)
        atualizar_jogando(dt)
        desenhar()
        iniciar_fase()
        concluir_fase()
        fim_de_jogo(motivo)
        aparar(pipa_voada, pontos, texto)
        perder_pipa(motivo)
    }
    class Cenario {
        atualizar(dt, velocidade)
        desenhar_fundo(tela)
        desenhar_frente(tela, tempo)
    }
    class Audio {
        ligado
        tocar(nome)
        alternar()
    }
    class PipaJogador {
        x
        y
        vx
        vy
        invencivel
        atualizar(dt, entrada_x, entrada_y, vento, peso)
        pontos_linha()
        altura_normalizada()
        desenhar(tela, tempo)
    }
    class Entidade {
        x
        y
        vivo
        andar(dt, velocidade)
    }
    class TorreFios {
        fios()
        postes()
        colide_com_pipa(pipa)
    }
    class Urubu {
        colide_com_pipa(pipa)
    }
    class PipaCerol {
        colide_com_pipa(pipa)
        corta_linha(pontos_linha)
    }
    class PipaVoada {
        tocou_pipa(pipa)
        tocou_linha(pontos_linha)
    }
    class Carretel {
        tocou_pipa(pipa)
    }
    class TextoFlutuante
    class Particula

    Jogo *-- Cenario
    Jogo *-- Audio
    Jogo *-- PipaJogador
    Jogo o-- "0..*" Entidade : obstáculos e coletáveis
    Jogo o-- "0..*" TextoFlutuante
    Jogo o-- "0..*" Particula
    Entidade <|-- TorreFios
    Entidade <|-- Urubu
    Entidade <|-- PipaCerol
    Entidade <|-- PipaVoada
    Entidade <|-- Carretel
```

## 4. Sequência: um quadro (frame) do jogo

```mermaid
sequenceDiagram
    participant M as main.py
    participant J as Jogo
    participant P as PipaJogador
    participant E as Entidades
    participant C as Cenario
    loop 60 vezes por segundo
        M->>J: tratar_evento() para cada tecla
        J->>J: atualizar vento (rajada)
        J->>P: atualizar(dt, teclas, vento, peso)
        J->>C: atualizar(dt, velocidade)
        J->>E: criar novos elementos (sorteio por fase)
        J->>E: atualizar(dt) cada um
        J->>P: pontos_linha()
        J->>E: colisões com a pipa e a linha
        J->>J: somar pontos, descontar tempo
        J->>J: verificar vitória ou derrota da fase
        J->>C: desenhar fundo
        J->>E: desenhar
        J->>P: desenhar
        J->>C: desenhar laje e chuva
        J->>J: desenhar HUD
    end
```

## 5. Sequência: aparar uma pipa voada

```mermaid
sequenceDiagram
    participant J as Jogo
    participant V as PipaVoada
    participant P as PipaJogador
    participant A as Audio
    J->>P: pontos_linha()
    J->>V: tocou_pipa(P)?
    alt encostou na pipa
        J->>J: aparar(V, 50, "Aparou!")
    else encostou na linha
        J->>V: tocou_linha(pontos)?
        J->>J: aparar(V, 75, "Na linha!")
    end
    J->>J: aparadas + 1, pontos, partículas
    J->>A: tocar("aparar")
```
