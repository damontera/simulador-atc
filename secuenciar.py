import math


class Secuencia:

    def __init__(self, app, directos, punto_espera, umbral, direccion_pista):
        self.app = app                    # aviones con el ILS armado
        self.directos = directos          # aviones que van directos a un punto
        self.punto_espera = punto_espera  # donde esperan dando vueltas
        self.umbral = umbral              # umbral de la pista
        self.direccion = direccion_pista  # direccion de aterrizaje
        self.activa = False
        self.orden = []
        self.modo = {}

    def activar(self, aeronaves, tiempo):
        aeronaves[:] = [a for a in aeronaves if tiempo >= a.t_entrada]
        self.orden = sorted(aeronaves, key=lambda a: a.altitud)
        self.modo.clear()
        self.activa = True

    def desactivar(self):
        self.activa = False

    def distancia_final(self, a):
        return -((a.x - self.umbral[0]) * self.direccion[0] + (a.y - self.umbral[1]) * self.direccion[1])

    def actualizar(self, aeronaves):
        if not self.activa:
            return
        self.orden = [a for a in self.orden if a in aeronaves]
        liberados = [a for a in self.orden if a in self.app]
        esperando = [a for a in self.orden if a not in self.app]

        # el siguiente solo sale cuando el anterior esta cerca de la pista
        bloqueado = False
        abajo = None
        d_abajo = None
        for a in liberados:
            d = self.distancia_final(a)
            if d > 7:
                bloqueado = True
            if d > 9 and (d_abajo is None or d > d_abajo):
                d_abajo = d
                abajo = a
        if esperando and not bloqueado and self.modo.get(esperando[0]) == "orbita":
            liberado = esperando.pop(0)
            self.app[liberado] = "armado"
            self.directos.pop(liberado, None)

        for w, a in enumerate(esperando):
            dist = math.hypot(a.x - self.punto_espera[0], a.y - self.punto_espera[1])
            modo = self.modo.get(a, "hacia")
            if modo == "hacia" and dist < 2.5:
                modo = "orbita"
            elif modo == "orbita" and dist > 5.5:
                modo = "hacia"
            self.modo[a] = modo
            if modo == "hacia":
                self.directos[a] = "XETAN"
            else:
                self.directos.pop(a, None)
                a.cambiar_rumbo((a.rumbo + 90) % 360)
            if a.velocidad_objetivo > 220:
                a.cambiar_velocidad(220)
            # cada avion en espera tiene su nivel, con 2000 pies entre uno y otro
            objetivo = 5000 + 2000 * w
            if w + 1 < len(esperando):
                objetivo = min(objetivo, esperando[w + 1].altitud - 1500)
            if w > 0:
                objetivo = max(objetivo, esperando[w - 1].altitud + 1500)
            elif abajo is not None:
                objetivo = max(objetivo, abajo.altitud + 1500)
            a.cambiar_altitud(round(objetivo))