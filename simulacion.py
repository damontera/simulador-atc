import math
import random
GIRO_2_MIN = 3
GIRO_4_MIN = 1.5

def calcular_desplazamiento(rumbo_grados, velocidad, dt):
    rumbo_radianes = math.radians(rumbo_grados)
    delta_x = velocidad * dt * math.sin(rumbo_radianes)
    delta_y = velocidad * dt * math.cos(rumbo_radianes)
    return delta_x, delta_y

def tasa_de_giro(velocidad, tasa_estandar=GIRO_2_MIN, alabeo_maximo=25):
    tasa_por_alabeo = 1091 * math.tan(math.radians(alabeo_maximo)) / max(velocidad, 1)
    return min(tasa_estandar, tasa_por_alabeo)


class Aeronave:
    def __init__(self, x, y, rumbo, velocidad,altitud, ratio_ascenso, ratio_descenso,indicativo, t_entrada=0,tasa_giro=GIRO_2_MIN):
        self.x = x
        self.y = y
        self.rumbo = rumbo
        self.rumbo_objetivo= rumbo
        self.velocidad = velocidad
        self.altitud = altitud
        self.altitud_objetivo=altitud
        self.ratio_ascenso=ratio_ascenso
        self.ratio_descenso=ratio_descenso
        self.indicativo = indicativo
        self.t_entrada = t_entrada
        self.tasa_giro = tasa_giro
    def mover(self, dt):
        diferencia= (self.rumbo_objetivo - self.rumbo + 180) % 360 - 180
        giro_maximo = tasa_de_giro(self.velocidad, self.tasa_giro) * dt
        if abs(diferencia) <= giro_maximo:
            self.rumbo = self.rumbo_objetivo
        elif diferencia > 0:
            self.rumbo = (self.rumbo + giro_maximo) % 360
        else:
            self.rumbo = (self.rumbo - giro_maximo) % 360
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
        self.rumbo_objetivo = nuevo_rumbo

    def cambiar_velocidad(self, nueva_velocidad):
        self.velocidad = nueva_velocidad

    def cambiar_altitud(self, nueva_altitud):
        self.altitud_objetivo = nueva_altitud

def crear_aeronave_aleatoria(radio,t_entrada):
    angulo=random.randrange(0,360,5)
    x=radio*math.sin(math.radians(angulo))
    y=radio*math.cos(math.radians(angulo))

    rumbo= (angulo +180 +random.randrange(-25,26,5))%360
    velocidad=random.randrange(200,400,5)
    altitud=random.randrange(8000,36001,1000)
    indicativo=random.choice(["IBE","RYR","VLG","AEA","TVF"]) + str(random.randint(1000,9999))
    tasa_giro=random.choice([GIRO_2_MIN, GIRO_4_MIN])
    return Aeronave(x,y,rumbo,velocidad,altitud,1500,1800,indicativo,t_entrada,tasa_giro)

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
