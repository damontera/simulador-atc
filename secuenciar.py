import math

RUMBO_ESPERA = 259
GIRO = -1
LARGO_TRAMO = 5.4
VELOCIDAD_ESPERA = 210
NIVEL_ESPERA = 5000
ANCHO_HIPODROMO = 2.5


class Secuencia:

    def __init__(self, app, directos, nombre_espera, punto_espera, umbral, direccion_pista, corregir_deriva=None):
        self.app = app
        self.directos = directos
        self.nombre_espera = nombre_espera
        self.punto_espera = punto_espera
        self.umbral = umbral
        self.direccion = direccion_pista
        self.dir_espera = (math.sin(math.radians(RUMBO_ESPERA)), math.cos(math.radians(RUMBO_ESPERA)))
        self.corregir = corregir_deriva
        self.activa = False
        self.orden = []
        self.modo = {}
        self.pendientes = []
        self.t_activacion = 0

    def activar(self, aeronaves, tiempo):
        self.pendientes = [a for a in aeronaves if tiempo < a.t_entrada]
        aeronaves[:] = [a for a in aeronaves if tiempo >= a.t_entrada]
        self.t_activacion = tiempo
        self.orden = sorted(aeronaves, key=lambda a: a.altitud)
        self.modo.clear()
        self.activa = True

    def desactivar(self, aeronaves, tiempo):
        retraso = tiempo - self.t_activacion
        for a in self.pendientes:
            a.t_entrada += retraso
        aeronaves.extend(self.pendientes)
        self.pendientes = []
        self.activa = False
        return retraso

    def distancia_final(self, a):
        return -((a.x - self.umbral[0]) * self.direccion[0] + (a.y - self.umbral[1]) * self.direccion[1])

    def dist_fijo(self, a):
        return math.hypot(a.x - self.punto_espera[0], a.y - self.punto_espera[1])

    def hipodromo(self):
        fx, fy = self.punto_espera
        ux, uy = self.dir_espera
        lx, ly = GIRO * uy, -GIRO * ux
        r = ANCHO_HIPODROMO / 2
        puntos = []
        c1x, c1y = fx + lx * r, fy + ly * r
        for k in range(0, 181, 15):
            a = math.radians(k)
            puntos.append((c1x + r * (math.cos(a) * lx + math.sin(a) * ux), c1y + r * (math.cos(a) * ly + math.sin(a) * uy)))
        p1x, p1y = fx - ux * LARGO_TRAMO, fy - uy * LARGO_TRAMO
        c2x, c2y = p1x + lx * r, p1y + ly * r
        for k in range(0, 181, 15):
            a = math.radians(k)
            puntos.append((c2x - r * (math.cos(a) * lx + math.sin(a) * ux), c2y - r * (math.cos(a) * ly + math.sin(a) * uy)))
        return puntos

    def rumbo_a(self, a, x, y):
        rumbo = math.degrees(math.atan2(x - a.x, y - a.y)) % 360
        if self.corregir is not None:
            rumbo = self.corregir(rumbo, a)
        return round(rumbo)

    def etiqueta(self):
        return f"ESPERA {RUMBO_ESPERA:03d} {NIVEL_ESPERA} ft {VELOCIDAD_ESPERA} kt"

    def rumbo_salida(self, a, salida):
        if self.corregir is not None:
            return round(self.corregir(salida, a))
        return round(salida)

    def flechas(self):
        fx, fy = self.punto_espera
        ux, uy = self.dir_espera
        lx, ly = GIRO * uy, -GIRO * ux
        m = LARGO_TRAMO / 2
        d = ANCHO_HIPODROMO
        return [(fx - ux * m, fy - uy * m, RUMBO_ESPERA),
                (fx - ux * m + lx * d, fy - uy * m + ly * d, (RUMBO_ESPERA + 180) % 360)]

    def patron_espera(self, a):
        modo = self.modo.get(a, "hacia")
        s = (a.x - self.punto_espera[0]) * self.dir_espera[0] + (a.y - self.punto_espera[1]) * self.dir_espera[1]
        salida = (RUMBO_ESPERA + 180) % 360
        if modo == "hacia":
            self.directos.pop(a, None)
            ex = self.punto_espera[0] - self.dir_espera[0] * LARGO_TRAMO
            ey = self.punto_espera[1] - self.dir_espera[1] * LARGO_TRAMO
            if math.hypot(a.x - ex, a.y - ey) < 1.0:
                modo = "acercando"
            else:
                a.cambiar_rumbo(self.rumbo_a(a, ex, ey))
        elif modo == "acercando":
            self.directos[a] = self.nombre_espera
            if self.dist_fijo(a) < 0.8:
                modo = "viraje1"
        elif modo == "viraje1":
            self.directos.pop(a, None)
            if abs((a.rumbo - salida + 180) % 360 - 180) < 10:
                modo = "alejando"
            else:
                a.cambiar_rumbo((a.rumbo + 90 * GIRO) % 360)
        elif modo == "alejando":
            self.directos.pop(a, None)
            a.cambiar_rumbo(self.rumbo_salida(a, salida))
            if s < -LARGO_TRAMO:
                modo = "viraje2"
        elif modo == "viraje2":
            if abs((a.rumbo - RUMBO_ESPERA + 180) % 360 - 180) < 10:
                modo = "acercando"
            else:
                a.cambiar_rumbo((a.rumbo + 90 * GIRO) % 360)
        self.modo[a] = modo

    def actualizar(self, aeronaves):
        if not self.activa:
            return
        self.orden = [a for a in self.orden if a in aeronaves]
        liberados = [a for a in self.orden if a in self.app]
        esperando = [a for a in self.orden if a not in self.app]

        bloqueado = False
        abajo = None
        d_abajo = None
        for a in liberados:
            d = self.distancia_final(a)
            if d > 5:
                bloqueado = True
            if d > 9 and (d_abajo is None or d > d_abajo):
                d_abajo = d
                abajo = a
        if esperando and not bloqueado and self.modo.get(esperando[0]) == "acercando" and self.dist_fijo(esperando[0]) < 4:
            liberado = esperando.pop(0)
            self.app[liberado] = "armado"
            self.directos.pop(liberado, None)

        for w, a in enumerate(esperando):
            self.patron_espera(a)
            if a.velocidad_objetivo > VELOCIDAD_ESPERA:
                a.cambiar_velocidad(VELOCIDAD_ESPERA)
            objetivo = NIVEL_ESPERA + 2000 * w
            if w + 1 < len(esperando):
                objetivo = min(objetivo, esperando[w + 1].altitud - 1500)
            if w > 0:
                objetivo = max(objetivo, esperando[w - 1].altitud + 1500)
            elif abajo is not None:
                objetivo = max(objetivo, abajo.altitud + 1500)
            a.cambiar_altitud(round(objetivo))