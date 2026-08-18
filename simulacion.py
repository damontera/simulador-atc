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

avion1=Aeronave(0,0,90,250,"IBE1234")
for i in range(5):
    avion1.mover(1)
    print(avion1.indicativo,avion1.x,avion1.y)
