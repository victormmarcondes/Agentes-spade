from spade.agent import Agent
from spade.behaviour import CyclicBehaviour

PAREDE = '1'
LIVRE = '0'
ENTRADA = '2'
SAIDA = '3'

DIRECOES = {}
VOLTA = {}

DIRECOES['E'] = (-1, 0)
DIRECOES['D'] = (1, 0)
DIRECOES['C'] = (0, -1)
DIRECOES['B'] = (0, 1)

VOLTA['E'] = 'D'
VOLTA['D'] = 'E'
VOLTA['C'] = 'B'
VOLTA['B'] = 'C'

def c2grid(arquivo):
    a = open(arquivo)
    l = []
    largura = 0
    grid = []

    for linha in a:
        linha = linha.rstrip('\n')
        if linha != '':
            l.append(linha)

    a.close()

    for linha in l:
        if len(linha) > largura:
            largura = len(linha)

    for linha in l:
        while len(linha)< largura:
            linha += PAREDE
        grid.append(list(linha))

    return grid



class Labirinto:
    def __init__(self,grid):
        self.grid = grid
        self.h = len(grid)
        self.l = len(grid[0])
        self.posicao = {}



    def dentro(self,x,y):

        if x<0 or x>= self.l:
            return False

        if y<0 or y>= self.h:
            return False


        return True



    def livre(self,x,y):

        if not self.dentro(x,y):
            return False
        if self.grid[y][x] == PAREDE:
            return False

        return True



    def achar_entrada(self):
        for y in range(self.h):
            for x in range(self.l):
                if self.grid[y][x]== ENTRADA:
                    return (x,y)
        return None


    def iniciar(self, agente):
        e = self.achar_entrada()
        if e is None:
            return False
        self.posicao[agente] = e
        return True

    def caminho_possivel(self,agente):

        x,y = self.posicao[agente]
        c_possiveis = []

        for dir in ['E', 'D', 'C', 'B']:
            dx,dy = DIRECOES[dir]
            if self.livre(x+dx,y+dy):
                c_possiveis.append(dir)

        return c_possiveis

    def mover(self,agente,dir):

        x,y = self.posicao[agente]
        dx,dy = DIRECOES[dir]
        x += dx
        y += dy

        if not self.livre(x,y):
            return False

        self.posicao[agente] = (x,y)


        return True

    def fim(self,agente):
        x,y = self.posicao[agente]
        return self.grid[y][x] == SAIDA


class AgenteLabirinto(Agent):

    class Comportamento(CyclicBehaviour):
        async def run(self):
            msg = await self.receive(timeout=10)
            if msg is None :
                return

            lab = self.agent.labirinto
            agente = msg.sender.bare
            nome = agente.split('@')[0]
            r = msg.make_reply()

            if agente not in lab.posicao:
                lab.iniciar(agente)

            p = msg.get_metadata('performative')

            if p == 'request':
                r.set_metadata('performative','inform')
                r.body = ''.join(lab.caminho_possivel(agente))

            elif p == 'subscribe':
                r.set_metadata('performative','inform')
                if lab.mover(agente,msg.body):
                   r.body = 'ok'
                else:
                   r.body = 'nok'

            elif p == 'query-if':
                if lab.fim(agente):
                    r.set_metadata('performative','inform-done')
                else:
                    r.set_metadata('performative','failure')

            await self.send(r)


    async def setup(self):
        self.add_behaviour(self.Comportamento())
