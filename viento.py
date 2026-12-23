import math
import re
import random


def leer_metar(texto):
    m = re.fullmatch(r"(\d{3}|VRB)(\d{2,3})(?:G(\d{2,3}))?KT", texto.strip().upper())
    if m is None:
        raise ValueError("Viento no valido. Ejemplos: 20015KT, 20015G25KT, VRB03KT")
    direccion, velocidad, racha = m.groups()
    return {
        "direccion": None if direccion == "VRB" else int(direccion),   # grados desde donde sopla
        "velocidad": int(velocidad),                                   # kt
        "racha": int(racha) if racha else None,                        # kt
    }


def componentes_viento(direccion, velocidad, rumbo):
    angulo = math.radians(direccion - rumbo)
    frente = velocidad * math.cos(angulo)
    cruzado = velocidad * math.sin(angulo)
    return frente, cruzado


def triangulo_velocidades(tas, rumbo, direccion, velocidad):
    r = math.radians(rumbo)
    w = math.radians(direccion + 180)
    norte = tas * math.cos(r) + velocidad * math.cos(w)
    este = tas * math.sin(r) + velocidad * math.sin(w)
    gs = math.hypot(norte, este)
    derrota = math.degrees(math.atan2(este, norte)) % 360
    return gs, derrota

class Viento:
    def __init__(self, texto, variable=False):
        datos = leer_metar(texto)
        self.vrb = datos["direccion"] is None
        if self.vrb:
            datos["direccion"] = random.randrange(0, 360, 10)
        self.direccion_base = datos["direccion"]
        self.velocidad_base = datos["velocidad"]
        self.racha = datos["racha"]
        self.variable = variable or self.vrb
        self.direccion = self.direccion_base
        self.velocidad = self.velocidad_base
        self.objetivo_dir = self.direccion
        self.objetivo_vel = self.velocidad
        self.t_cambio = 0

    def actualizar(self, dt):
        if not self.variable:
            return
        self.t_cambio = self.t_cambio - dt
        if self.t_cambio <= 0:
            self.objetivo_dir = (self.direccion_base + random.randint(-40, 40)) % 360
            tope = self.racha if self.racha else self.velocidad_base + 8
            self.objetivo_vel = random.randint(max(self.velocidad_base - 5, 0), tope)
            self.t_cambio = random.randint(60, 180)
        diferencia = (self.objetivo_dir - self.direccion + 180) % 360 - 180
        paso = 0.4 * dt
        if abs(diferencia) <= paso:
            self.direccion = self.objetivo_dir
        elif diferencia > 0:
            self.direccion = (self.direccion + paso) % 360
        else:
            self.direccion = (self.direccion - paso) % 360
        paso_vel = 0.1 * dt
        if abs(self.objetivo_vel - self.velocidad) <= paso_vel:
            self.velocidad = self.objetivo_vel
        elif self.objetivo_vel > self.velocidad:
            self.velocidad = self.velocidad + paso_vel
        else:
            self.velocidad = self.velocidad - paso_vel

    def vector(self):
        return (self.direccion, self.velocidad)

    def texto(self):
        v = round(self.velocidad)
        if self.vrb:
            return f"VRB{v:02d}KT"
        d = round(self.direccion / 10) * 10 % 360
        if d == 0:
            d = 360
        racha = f"G{self.racha:02d}" if self.racha else ""
        return f"{d:03d}{v:02d}{racha}KT"


def viento_aleatorio():
    direccion = random.randrange(10, 361, 10)
    velocidad = random.choice([3, 5, 8, 10, 12, 15, 18, 20, 25])
    racha = ""
    if velocidad >= 12 and random.random() < 0.4:
        racha = f"G{velocidad + random.choice([8, 10, 12]):02d}"
    return f"{direccion:03d}{velocidad:02d}{racha}KT"


if __name__ == "__main__":
    print(leer_metar("20015G25KT"))
    print(leer_metar("VRB03KT"))
    # TAS 200 kt, rumbo 202, viento del 202 a 20 kt: viento de cara
    print([round(x, 1) for x in triangulo_velocidades(200, 202, 202, 20)])   # GS 180, derrota 202
    # viento del 292 (desde la derecha) a 20 kt
    print([round(x, 1) for x in triangulo_velocidades(200, 202, 292, 20)])   # GS ~201, derrota ~196.3
    print([round(x, 1) for x in componentes_viento(292, 20, 202)])           # frente 0, cruzado 20
