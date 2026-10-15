import math

def calcular_desplazamiento(rumbo_grados, velocidad, dt):
    rumbo_radianes = math.radians(rumbo_grados)
    delta_x = velocidad * dt * math.sin(rumbo_radianes)
    delta_y = velocidad * dt * math.cos(rumbo_radianes)
    return delta_x, delta_y


class Aeronave:
    def __init__(self, x, y, rumbo, velocidad,altitud, ratio_ascenso, ratio_descenso,indicativo, t_entrada=0):
        self.x = x
        self.y = y
        self.rumbo = rumbo
        self.velocidad = velocidad
        self.altitud = altitud
        self.altitud_objetivo=altitud
        self.ratio_ascenso=ratio_ascenso
        self.ratio_descenso=ratio_descenso
        self.indicativo = indicativo
        self.t_entrada = t_entrada
    def mover(self, dt):
        dt_horas=dt/3600
        rumbo_radianes = math.radians(self.rumbo)
        delta_x = self.velocidad * dt_horas * math.sin(rumbo_radianes)
        delta_y = self.velocidad * dt_horas * math.cos(rumbo_radianes)
        self.x = self.x + delta_x
        self.y = self.y + delta_y

        if self.altitud < self.altitud_objetivo:
            cambio_maximo = (self.ratio_ascenso / 60) * dt
            falta = self.altitud_objetivo - self.altitud
            self.altitud = self.altitud + min(cambio_maximo, falta)
        elif self.altitud > self.altitud_objetivo:
            cambio_maximo = (self.ratio_descenso / 60) * dt
            falta = self.altitud - self.altitud_objetivo
            self.altitud = self.altitud - min(cambio_maximo, falta)

    def cambiar_rumbo(self,nuevo_rumbo):
        self.rumbo = nuevo_rumbo

    def cambiar_velocidad(self, nueva_velocidad):
        self.velocidad = nueva_velocidad

    def cambiar_altitud(self, nueva_altitud):
        self.altitud_objetivo = nueva_altitud

avion1 = Aeronave(0, 0, 90, 250, 32000, 1500, 1800, "IBE1234")
avion2 = Aeronave(10, 5, 180, 300,35000, 1500, 1800, "VLG5678")
avion3 = Aeronave(-5, 8, 45, 220,30000, 1500, 1800,"RYR9012")
avion1.cambiar_altitud(31000)
aeronaves = [avion1, avion2, avion3]

tiempo_total = 60
tiempo_actual = 0

while tiempo_actual < tiempo_total:
    for aeronave in aeronaves:
        aeronave.mover(1)

    if tiempo_actual % 10 == 0:
        for aeronave in aeronaves:
            print(tiempo_actual, aeronave.indicativo, round(aeronave.x, 2), round(aeronave.y, 2),aeronave.altitud)

    tiempo_actual = tiempo_actual + 1
