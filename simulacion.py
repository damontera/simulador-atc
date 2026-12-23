import math
import random
from catalogo_tipos import CATALOGO_TIPOS
from atmosfera import ias_a_tas
from viento import triangulo_velocidades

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
    def __init__(self, x, y, rumbo, velocidad,altitud, ratio_ascenso, ratio_descenso,indicativo, t_entrada=0,tasa_giro=GIRO_2_MIN, aceleracion=1.5, deceleracion=2.0, tipo=""):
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
        self.tipo= tipo
        self.tas= velocidad
        self.gs=velocidad
        self.derrota=rumbo
    

    def mover(self, dt,viento=(0,0)):
        diferencia= (self.rumbo_objetivo - self.rumbo + 180) % 360 - 180
        giro_maximo = tasa_de_giro(self.tas, self.tasa_giro) * dt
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
        self.tas = ias_a_tas(self.velocidad, self.altitud)
        self.gs, self.derrota = triangulo_velocidades(self.tas, self.rumbo, viento[0], viento[1])
        derrota_radianes = math.radians(self.derrota)
        self.x = self.x + self.gs * dt_horas * math.sin(derrota_radianes)
        self.y = self.y + self.gs * dt_horas * math.cos(derrota_radianes)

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

def crear_aeronave_aleatoria(radio, t_entrada):
    angulo = random.randrange(0, 360, 5)
    x = radio * math.sin(math.radians(angulo))
    y = radio * math.cos(math.radians(angulo))
    rumbo = (angulo + 180 + random.randrange(-25, 26, 5)) % 360

    # Elegimos un tipo del catálogo (solo los que tienen velocidad FAA)
    tipos = [t for t, d in CATALOGO_TIPOS.items() if d["vel_aproximacion_kt_faa"]]
    tipo = random.choice(tipos)
    ficha = CATALOGO_TIPOS[tipo]

    # Velocidad y altitud de entrada según la categoría (reglas de juego)
    v_aprox = ficha["vel_aproximacion_kt_faa"]
    velocidad = random.randrange(int(v_aprox * 1.4), int(v_aprox * 2.2), 5)
    if ficha["categoria"] == "ligero":
        altitud = random.randrange(2000, 6001, 500)
        indicativo = "EC" + "".join(random.choices("ABCDEFGHJKLMNPQRSTUVXYZ", k=3))
    else:
        if ficha["categoria"] == "turbohelice":
            altitud = random.randrange(6000, 16001, 1000)
        else:
            altitud = random.randrange(8000, 36001, 1000)
        indicativo = random.choice(["IBE", "RYR", "VLG", "AEA", "TVF"]) + str(random.randint(1000, 9999))

    return Aeronave(x, y, rumbo, velocidad, altitud, 1500, 1800, indicativo, t_entrada,
                    ficha["tasa_giro"], ficha["aceleracion"], ficha["deceleracion"], tipo)
