from spade.agent import Agent
from spade.behaviour import CyclicBehaviour
from spade.message import Message

LABIRINTO = 'labirinto@localhost'
PAI = 'pai@localhost'

class Filho(Agent):

    async def mover_agente(self,direcao):
        msg = Message(to=LABIRINTO,body=direcao)

        msg.set_metadata('performative','subscribe')

        await self.comportamento.send(msg)

        r = await self.comportamento.receive(timeout=10)
        return r.body



    async def seguir(self,caminho):
        i = 0

        for dir in caminho:
          await self.mover_agente(dir)
          i += 1
          print('f - andei',dir,i,'/',len(caminho))

        return 'ok'



    class Comportamento(CyclicBehaviour):
        async def run(self):
            msg = await self.receive(timeout=10)
            if msg is None :
                return

            await self.agent.seguir(msg.body)
            print('f - chegei')

            r = Message(to=PAI,body='chegei')
            r.set_metadata('performative','inform')
            await self.send(r)

            await self.agent.stop()



    async def setup(self):
        self.comportamento = self.Comportamento()
        self.add_behaviour(self.comportamento)
