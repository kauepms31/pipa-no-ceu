"""Pipa no Céu - ponto de entrada.

No computador:
    pip install pygame
    python main.py

No navegador (gera a versão web):
    pip install pygbag
    pygbag --build .       (rodar de dentro desta pasta)
"""

import asyncio

from jogo import Jogo

if __name__ == "__main__":
    asyncio.run(Jogo().executar())
