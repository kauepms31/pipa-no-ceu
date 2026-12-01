"""Ranking das melhores pontuações, salvo em um arquivo JSON ao lado do jogo."""

import json
import os
from datetime import datetime

from config import ARQUIVO_RANKING, TAMANHO_RANKING

CAMINHO = os.path.join(os.path.dirname(os.path.abspath(__file__)), ARQUIVO_RANKING)


def carregar():
    try:
        with open(CAMINHO, encoding="utf-8") as arquivo:
            dados = json.load(arquivo)
        return [d for d in dados if "pontos" in d][:TAMANHO_RANKING]
    except (OSError, ValueError):
        return []


def registrar(pontos, fase_alcancada, venceu):
    """Adiciona uma partida ao ranking. Devolve a posição (1..N) ou None."""
    lista = carregar()
    entrada = {
        "pontos": int(pontos),
        "fase": fase_alcancada,
        "venceu": venceu,
        "data": datetime.now().strftime("%d/%m/%Y %H:%M"),
    }
    lista.append(entrada)
    lista.sort(key=lambda d: d["pontos"], reverse=True)
    lista = lista[:TAMANHO_RANKING]
    try:
        with open(CAMINHO, "w", encoding="utf-8") as arquivo:
            json.dump(lista, arquivo, ensure_ascii=False, indent=2)
    except OSError:
        pass
    return lista.index(entrada) + 1 if entrada in lista else None
