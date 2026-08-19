import math

def calcular_desplazamiento(rumbo_grados, velocidad, dt):
    rumbo_radianes = math.radians(rumbo_grados)
    delta_x = velocidad * dt * math.sin(rumbo_radianes)
    delta_y = velocidad * dt * math.cos(rumbo_radianes)
    return delta_x, delta_y


class Aeronave:
    def __init__(self, x, y, rumbo, velocidad, indicativo):
        self.x = x
        self.y = y
        self.rumbo = rumbo
        self.velocidad = velocidad
        self.indicativo = indicativo

    def mover(self, dt):
        dt_horas=dt/3600
        rumbo_radianes = math.radians(self.rumbo)
        delta_x = self.velocidad * dt_horas * math.sin(rumbo_radianes)
        delta_y = self.velocidad * dt_horas * math.cos(rumbo_radianes)
        self.x = self.x + delta_x
        self.y = self.y + delta_y
    def cambiar_rumbo(self,nuevo_rumbo):
        self.rumbo = nuevo_rumbo
    def cambiar_velocidad(self, nueva_velocidad):
        self.velocidad = nueva_velocidad

avion1 = Aeronave(0, 0, 90, 250, "IBE1234")
avion2 = Aeronave(10, 5, 180, 300, "VLG5678")
avion3 = Aeronave(-5, 8, 45, 220, "RYR9012")

aeronaves = [avion1, avion2, avion3]
for aeronave in aeronaves:
    aeronave.mover(1)
    print(aeronave.indicativo,aeronave.x,aeronave.y,aeronave.velocidad)
avion1.cambiar_rumbo(270)
avion1.cambiar_velocidad(300)
avion1.mover(1)
print(avion1.indicativo, avion1.x, avion1.y,avion1.velocidad)

