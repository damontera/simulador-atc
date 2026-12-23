import json
import math
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
import numpy as np
import pygame

from aeropuertos import LEJR

MITAD_MN = 43          # el mapa cubre 43 millas a cada lado del aeropuerto
PIXELES_POR_MN = 12    # nitidez del mapa

# Mismo origen y mismo giro de 1 grado que usa el radar
pista = LEJR["pistas"]["20"]
contraria = LEJR["pistas"]["02"]
lat0 = (pista["umbral"]["lat"] + contraria["umbral"]["lat"]) / 2
lon0 = (pista["umbral"]["lon"] + contraria["umbral"]["lon"]) / 2
giro = math.radians(-LEJR["declinacion_mag_deg"])


def a_local(lat, lon):
    """Pasa lat y lon a millas este y norte respecto al aeropuerto, ya girado al norte magnetico."""
    norte = (lat - lat0) * 60
    este = (lon - lon0) * 60 * math.cos(math.radians(lat0))
    return (este * math.cos(giro) + norte * math.sin(giro),
            -este * math.sin(giro) + norte * math.cos(giro))


def leer_terreno(ruta):
    """Lee el archivo ArcGrid del IGN y devuelve la matriz de alturas y sus datos geograficos."""
    with open(ruta, "r", errors="ignore") as archivo:
        cabecera = {}
        for _ in range(6):
            nombre, valor = archivo.readline().split()
            cabecera[nombre.lower()] = float(valor)
        filas = int(cabecera["nrows"])
        alturas = np.loadtxt(archivo, max_rows=filas)
    return alturas, cabecera


def sombreado(alturas, cabecera):
    """Luz desde el noroeste para que las montanas se vean en relieve."""
    dx = cabecera["dx"] * 111320 * math.cos(math.radians(lat0))
    dy = cabecera["dy"] * 110574
    d_fila, d_col = np.gradient(alturas * 2.5, dy, dx)   # el 2.5 exagera el relieve
    pendiente = np.arctan(np.hypot(d_col, d_fila))
    orientacion = np.arctan2(-d_col, d_fila)
    acimut, altura_sol = math.radians(315), math.radians(40)
    luz = (math.sin(altura_sol) * np.cos(pendiente)
           + math.cos(altura_sol) * np.sin(pendiente) * np.cos(acimut - orientacion))
    return np.clip(luz, 0, 1)


def muestrear(matriz, filas_f, cols_f):
    """Lee la matriz en posiciones decimales mezclando las 4 celdas vecinas."""
    alto, ancho = matriz.shape
    filas_f = np.clip(filas_f, 0, alto - 1.001)
    cols_f = np.clip(cols_f, 0, ancho - 1.001)
    f0, c0 = filas_f.astype(int), cols_f.astype(int)
    tf, tc = filas_f - f0, cols_f - c0
    return ((1 - tf) * (1 - tc) * matriz[f0, c0] + (1 - tf) * tc * matriz[f0, c0 + 1]
            + tf * (1 - tc) * matriz[f0 + 1, c0] + tf * tc * matriz[f0 + 1, c0 + 1])


def pintar_relieve(alturas, cabecera):
    lado = 2 * MITAD_MN * PIXELES_POR_MN
    indices = (np.arange(lado) + 0.5) / PIXELES_POR_MN
    x = indices[None, :] - MITAD_MN                 # millas al este, magnetico
    y = MITAD_MN - indices[:, None]                 # millas al norte, magnetico
    x, y = np.broadcast_arrays(x, y)
    este = x * math.cos(giro) - y * math.sin(giro)
    norte = x * math.sin(giro) + y * math.cos(giro)
    lat = lat0 + norte / 60
    lon = lon0 + este / (60 * math.cos(math.radians(lat0)))

    lat_arriba = cabecera["yllcorner"] + cabecera["nrows"] * cabecera["dy"]
    filas_f = (lat_arriba - lat) / cabecera["dy"] - 0.5
    cols_f = (lon - cabecera["xllcorner"]) / cabecera["dx"] - 0.5
    z = muestrear(alturas, filas_f, cols_f)
    luz = muestrear(sombreado(alturas, cabecera), filas_f, cols_f)

    puntos_altura = [0, 60, 250, 600, 1000, 1500]
    colores = np.array([(88, 120, 72), (118, 138, 84), (150, 146, 96),
                        (160, 140, 110), (180, 168, 150), (215, 212, 205)], dtype=float)
    imagen = np.stack([np.interp(z, puntos_altura, colores[:, i]) for i in range(3)], axis=-1)
    imagen *= (0.45 + 0.75 * luz)[..., None]
    mar = z <= 0.01
    imagen[mar] = (26, 50, 72)
    return np.clip(imagen, 0, 255).astype(np.uint8), mar


def a_pixel(lat, lon):
    x, y = a_local(lat, lon)
    return ((x + MITAD_MN) * PIXELES_POR_MN, (MITAD_MN - y) * PIXELES_POR_MN)


def pintar_vectores(superficie, elementos):
    colores = {
        ("waterway", "river"): (70, 125, 170),
        ("natural", "coastline"): (205, 220, 210),
        ("highway", "primary"): (150, 128, 88),
        ("highway", "trunk"): (205, 170, 100),
        ("highway", "motorway"): (235, 195, 110),
    }
    orden = [("highway", "primary"), ("highway", "trunk"), ("waterway", "river"),
             ("natural", "coastline"), ("highway", "motorway")]
    for clave in orden:
        color = colores[clave]
        for e in elementos:
            if e["type"] != "way" or "geometry" not in e:
                continue
            if e["tags"].get(clave[0]) != clave[1]:
                continue
            puntos = [a_pixel(p["lat"], p["lon"]) for p in e["geometry"]]
            if len(puntos) > 1:
                pygame.draw.aalines(superficie, color, False, puntos)


if __name__ == "__main__":
    pygame.init()
    print("Leyendo terreno...")
    alturas, cabecera = leer_terreno("datos/mdt200.asc")
    print("Pintando relieve...")
    imagen, mar = pintar_relieve(alturas, cabecera)
    lado = imagen.shape[0]
    superficie = pygame.Surface((lado, lado))
    pygame.surfarray.blit_array(superficie, imagen.swapaxes(0, 1))
    print("Dibujando costa, rios y carreteras...")
    with open("datos/osm.json", encoding="utf-8") as archivo:
        elementos = json.load(archivo)["elements"]
    pintar_vectores(superficie, elementos)
    pygame.image.save(superficie, "datos/fondo.png")
    with open("datos/fondo.json", "w") as archivo:
        json.dump({"mitad_mn": MITAD_MN, "pixeles_por_mn": PIXELES_POR_MN}, archivo)
    print("Mapa guardado en datos/fondo.png,", lado, "x", lado, "pixeles")