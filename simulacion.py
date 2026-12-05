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
    def __init__(self, x, y, rumbo, velocidad,altitud, ratio_ascenso, ratio_descenso,indicativo, t_entrada=0,tasa_giro=GIRO_2_MIN, aceleracion=1.5, deceleracion=2.0):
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
        self.velocidad_objetivo = velocidad
        self.aceleracion = aceleracion
        self.deceleracion = deceleracion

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
        if self.velocidad < self.velocidad_objetivo:
            self.velocidad = min(self.velocidad + self.aceleracion * dt, self.velocidad_objetivo)
        elif self.velocidad > self.velocidad_objetivo:
            self.velocidad = max(self.velocidad - self.deceleracion * dt, self.velocidad_objetivo)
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
        self.velocidad_objetivo = nueva_velocidad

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
    return Aeronave(x,y,rumbo,velocidad,altitud,1500,1800,indicativo,t_entrada,tasa_giro,1.5,2.0)
