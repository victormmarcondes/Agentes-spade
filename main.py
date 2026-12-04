import asyncio
import spade

from labirinto import Labirinto
from labirinto import c2grid
from labirinto import AgenteLabirinto
from pai import Pai
from filho import Filho


async def main():

    grid = c2grid('lab.txt')
    lab = Labirinto(grid)

    agente = AgenteLabirinto('labirinto@localhost', '666')
    agente.labirinto = lab
    await agente.start()

    filho = Filho('filho@localhost', '666')
    await filho.start()

    await asyncio.sleep(1)

    pai = Pai('pai@localhost', '666')
    await pai.start()

    await spade.wait_until_finished([pai, filho])
    await agente.stop()


spade.run(main())