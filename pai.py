import asyncio
from spade.agent import Agent
from spade.behaviour import OneShotBehaviour
from spade.message import Message
from labirinto import DIRECOES, VOLTA

LABIRINTO = 'labirinto@localhost'
FILHO = 'filho@localhost'


class Pai(Agent):

    async def perguntar(self,performativa,corpo):
        msg = Message(to=LABIRINTO,body=corpo)
        msg.set_metadata('performative',performativa)
        await self.comportamento.send(msg)

        r = await self.comportamento.receive(timeout=10)

        return r

    async def perguntar_caminho(self):
        r = await self.perguntar('request','caminhos')
        return r.body

    async def mover_agente(self,dir):

        r = await self.perguntar('subscribe',dir)
        ok = r.body == 'ok'
        if ok:
            dx,dy = DIRECOES[dir]
            self.x += dx
            self.y += dy
            print('p - andei',dir,'estou',(self.x,self.y))

        return ok

    async def chegou(self):
        r = await self.perguntar('query-if','objetivo')
        return r.get_metadata('performative') == 'inform-done'


    def escolher_dir(self,opcoes):

        for dir in opcoes:
            dx,dy = DIRECOES[dir]
            proximo = (self.x + dx, self.y + dy)

            if proximo not in self.visitados:
                return dir

        return None

    async def resolver(self):
        while True:
            opc = await self.perguntar_caminho()
            escolha = self.escolher_dir(opc)

            if escolha is not None:
                ok = await self.mover_agente(escolha)
                if ok:
                    self.visitados.append((self.x,self.y))
                    self.caminho.append(escolha)
            else:
                ultima = self.caminho.pop()
                await self.mover_agente(VOLTA[ultima])

            if await self.chegou():
                return self.caminho_para_o_filho()



    def caminho_para_o_filho(self):

        caminho = ''

        for direcao in self.caminho:
            caminho+= direcao

        return caminho



    class Comportamento(OneShotBehaviour):
        async def run(self):
            await asyncio.sleep(0.5)
            caminho = await self.agent.resolver()
            print('p - cheguei')

            msg = Message(to=FILHO,body=caminho)

            msg.set_metadata('performative','propose')

            await self.send(msg)

            r = await self.receive(timeout=60)
            await self.agent.stop()

    async def setup(self):

        self.x = 0
        self.y = 0
        self.visitados = []
        self.visitados.append((0,0))
        self.caminho = []

        self.comportamento = self.Comportamento()
        self.add_behaviour(self.comportamento)
