import math
import pygame
import os
import sys
from catalogo_tipos import CATALOGO_TIPOS
from aeropuertos import LEJR
from simulacion import Aeronave, crear_aeronave_aleatoria
from viento import Viento, viento_aleatorio, componentes_viento
from secuenciar import Secuencia

def ruta(relativa):
    base = getattr(sys, "_MEIPASS", os.path.abspath("."))
    return os.path.join(base, relativa)

pygame.init()


ancho_radar= 800
ancho_panel=470
ancho = ancho_radar +ancho_panel
alto = 600
radio_espacio_aereo_mn = 40
factor_tiempo = 4

pantalla = pygame.display.set_mode((ancho, alto))
pygame.display.set_caption("Radar ATC")
fuente = pygame.font.SysFont("consolas", 16)
fuente_atr = pygame.font.SysFont("consolas", 9)
reloj = pygame.time.Clock()
color_fondo = (7, 13, 10)
estela = pygame.Surface((ancho_radar, alto), pygame.SRCALPHA)

escala_base = alto / (2 * radio_espacio_aereo_mn)
zoom = 1.0
escala = escala_base
radio_pixeles = radio_espacio_aereo_mn * escala

mapa = pygame.image.load(ruta("datos/fondo.png")).convert()
pixeles_por_mn_mapa = 12
mapa_visible = True
fondo_listo = None

def convertir_a_pixeles(x, y, ancho, alto, escala):
    pixel_x = ancho // 2 + (x * escala)
    pixel_y = alto // 2 - (y * escala)
    return pixel_x, pixel_y

def preparar_fondo():
    """Compone el mapa recortado y escalado para el zoom actual."""
    f = escala / pixeles_por_mn_mapa
    zona = pygame.Rect(0, 0, ancho_radar / f, alto / f)
    zona.center = mapa.get_rect().center
    recorte = zona.clip(mapa.get_rect())
    tamano = (max(1, round(recorte.width * f)), max(1, round(recorte.height * f)))
    destino = (round((recorte.x - zona.x) * f), round((recorte.y - zona.y) * f))
    fondo = pygame.Surface((ancho_radar, alto))
    fondo.fill(color_fondo)
    fondo.blit(pygame.transform.smoothscale(mapa.subsurface(recorte), tamano), destino)
    oscuro = pygame.Surface((ancho_radar, alto))
    oscuro.set_alpha(120)
    fondo.blit(oscuro, (0, 0))
    mascara = pygame.Surface((ancho_radar, alto))
    mascara.fill(color_fondo)
    mascara.set_colorkey((255, 0, 255))
    pygame.draw.circle(mascara, (255, 0, 255), (ancho_radar // 2, alto // 2), radio_pixeles)
    fondo.blit(mascara, (0, 0))
    return fondo

def linea_discontinua(superficie, color, p1, p2, trazo=8, hueco=6):
    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]
    longitud = math.hypot(dx, dy)
    if longitud == 0:
        return
    ux = dx / longitud
    uy = dy / longitud
    d = 0
    while d < longitud:
        fin = min(d + trazo, longitud)
        pygame.draw.line(superficie, color, (p1[0] + ux * d, p1[1] + uy * d), (p1[0] + ux * fin, p1[1] + uy * fin), 1)
        d = d + trazo + hueco

def mostrar_menu():
    opciones = [("5 aviones", 5), ("10 aviones", 10), ("15 aviones", 15), ("20 aviones", 20), ("Continuo", None)]
    fuente_titulo = pygame.font.SysFont("consolas", 32)
    botones = []
    for i, (texto, valor) in enumerate(opciones):
        botones.append((pygame.Rect(ancho // 2 - 150, 170 + i * 52, 300, 42), texto, valor))
    boton_dificultad = pygame.Rect(ancho // 2 - 150, 450, 300, 36)
    realista = False
    while True:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit
            if evento.type == pygame.MOUSEBUTTONDOWN:
                if boton_dificultad.collidepoint(evento.pos):
                    realista = not realista
                for rect, texto, valor in botones:
                    if rect.collidepoint(evento.pos):
                        return valor, realista
        pantalla.fill(color_fondo)
        titulo = fuente_titulo.render("RADAR ATC  -  JEREZ LEJR", True, (111, 191, 138))
        pantalla.blit(titulo, (ancho // 2 - titulo.get_width() // 2, 60))
        subtitulo = fuente.render("Elige cuantos aviones quieres aterrizar", True, (215, 240, 225))
        pantalla.blit(subtitulo, (ancho // 2 - subtitulo.get_width() // 2, 118))
        for rect, texto, valor in botones:
            pygame.draw.rect(pantalla, (25, 45, 35), rect)
            pygame.draw.rect(pantalla, (111, 191, 138), rect, 1)
            t = fuente.render(texto, True, (215, 240, 225))
            pantalla.blit(t, (rect.centerx - t.get_width() // 2, rect.centery - t.get_height() // 2))
        pygame.draw.rect(pantalla, (40, 90, 50) if realista else (25, 45, 35), boton_dificultad)
        pygame.draw.rect(pantalla, (111, 191, 138), boton_dificultad, 1)
        texto_dif = "Aterrizaje: realista" if realista else "Aterrizaje: recreativo"
        t = fuente.render(texto_dif, True, (255, 210, 75))
        pantalla.blit(t, (boton_dificultad.centerx - t.get_width() // 2, boton_dificultad.centery - t.get_height() // 2))
        pygame.display.flip()
        reloj.tick(30)

def pantalla_final(aterrizados, penalizaciones, total):
    ventana = pygame.display.set_mode((ancho, alto))
    fuente_titulo = pygame.font.SysFont("consolas", 32)
    puntos = max(0, aterrizados * 10 - penalizaciones * 5)
    if total is None:
        linea_aterrizados = f"Aterrizados: {aterrizados}"
    else:
        linea_aterrizados = f"Aterrizados: {aterrizados} de {total}"
    while True:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT or evento.type == pygame.KEYDOWN:
                return
        ventana.fill(color_fondo)
        titulo = fuente_titulo.render("FIN DE LA PARTIDA", True, (111, 191, 138))
        ventana.blit(titulo, (ancho // 2 - titulo.get_width() // 2, 120))
        for i, (texto, color) in enumerate([(linea_aterrizados, (215, 240, 225)), (f"Penalizaciones: {penalizaciones}", (255, 138, 122)), (f"Puntuacion: {puntos}", (255, 210, 75))]):
            t = fuente_titulo.render(texto, True, color)
            ventana.blit(t, (ancho // 2 - t.get_width() // 2, 220 + i * 55))
        t = fuente.render("Pulsa cualquier tecla para salir", True, (150, 170, 155))
        ventana.blit(t, (ancho // 2 - t.get_width() // 2, 450))
        pygame.display.flip()
        reloj.tick(30)

def rect_boton_app(i):
    return pygame.Rect(ancho_radar+ancho_panel - 70, 20 + i * 30 - 3, 60, 20)

def calcular_distancia(x1, y1, x2, y2):
    return math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)
pista = LEJR["pistas"]["20"]
contraria = LEJR["pistas"]["02"]
lat0 = (pista["umbral"]["lat"] + contraria["umbral"]["lat"]) / 2
lon0 = (pista["umbral"]["lon"] + contraria["umbral"]["lon"]) / 2

def rumbo_con_deriva(derrota_deseada,aeronave):
    frente, cruzado=(componentes_viento(viento.direccion,viento.velocidad,derrota_deseada))
    angulo=math.degrees(math.asin(max(-1,min(1,cruzado/aeronave.tas))))
    return(derrota_deseada+angulo)%360
def crear_rosa(r):
    verde = (111, 191, 138)
    tenue = (60, 120, 85)
    lado = 2 * (r + 18)
    rosa = pygame.Surface((lado, lado), pygame.SRCALPHA)
    c = lado // 2
    fuente_peq = pygame.font.Font(None, 15)
    pygame.draw.circle(rosa, (10, 20, 15, 235), (c, c), r + 14)
    pygame.draw.circle(rosa, verde, (c, c), r, 1)
    pygame.draw.circle(rosa, tenue, (c, c), r + 14, 1)
    for grados in range(0, 360, 10):
        a = math.radians(grados)
        if grados % 30 == 0:
            largo = 9
        else:
            largo = 5
        p1 = (c + (r - largo) * math.sin(a), c - (r - largo) * math.cos(a))
        p2 = (c + r * math.sin(a), c - r * math.cos(a))
        pygame.draw.line(rosa, verde, p1, p2, 1)
    for grados in range(0, 360, 30):
        a = math.radians(grados)
        if grados == 0:
            texto = "N"
        elif grados == 90:
            texto = "E"
        elif grados == 180:
            texto = "S"
        elif grados == 270:
            texto = "O"
        else:
            texto = str(grados // 10)
        if texto in "NESO":
            letra = fuente.render(texto, True, (255, 255, 255))
        else:
            letra = fuente_peq.render(texto, True, verde)
        x = c + (r + 8) * math.sin(a) - letra.get_width() / 2
        y = c - (r + 8) * math.cos(a) - letra.get_height() / 2
        rosa.blit(letra, (x, y))
    return rosa


def crear_aguja(r):
    amarillo = (255, 210, 75)
    ampliacion = 8
    lado = 2 * r + 10
    grande = pygame.Surface((lado * ampliacion, lado * ampliacion), pygame.SRCALPHA)
    c = lado * ampliacion / 2

    def punto(largo, ancho):
        return (c + ancho * ampliacion, c - largo * ampliacion)

    flecha = [punto(0.85 * r, 0), punto(0.3 * r, 7), punto(0.3 * r, 3), punto(-0.6 * r, 3),
              punto(-0.6 * r, -3), punto(0.3 * r, -3), punto(0.3 * r, -7)]
    pygame.draw.polygon(grande, amarillo, flecha)
    pygame.draw.circle(grande, (10, 20, 15), (c, c), 3 * ampliacion)
    return pygame.transform.smoothscale(grande, (lado, lado))


def dibujar_brujula(superficie, rosa, aguja, cx, cy, direccion_viento):
    superficie.blit(rosa, (cx - rosa.get_width() // 2, cy - rosa.get_height() // 2))
    if direccion_viento is None:
        t = fuente.render("VRB", True, (255, 210, 75))
        superficie.blit(t, (cx - t.get_width() / 2, cy - t.get_height() / 2))
        return
    girada = pygame.transform.rotozoom(aguja, -(direccion_viento + 180), 1)
    superficie.blit(girada, (cx - girada.get_width() // 2, cy - girada.get_height() // 2))

def dibujar_ayuda(superficie, ancho_radar, alto):
    lineas = [
        ("Clic en una aeronave", "seleccionarla"),
        ("H, cifras y Enter", "ordenar rumbo"),
        ("V, cifras y Enter", "ordenar velocidad"),
        ("A, cifras y Enter", "ordenar altitud"),
        ("Clic aeronave y punto", "ir directo"),
        ("P o botón APP", "aproximación ILS"),
        ("ATERRIZAR TODOS", "llegada en secuencia"),
        ("Esc", "cancelar"),
        ("Rueda del ratón", "zoom"),
        ("+ y -", "velocidad del tiempo"),
        ("W y R", "viento variable y nuevo"),
        ("M", "mostrar u ocultar mapa"),
        ("Tab", "plegar el panel"),
        ("Q", "terminar la partida"),
        ("Espacio", "continuar"),
    ]
    ancho_caja = 540
    alto_caja = 60 + len(lineas) * 22
    x0 = ancho_radar // 2 - ancho_caja // 2
    y0 = 45
    caja = pygame.Surface((ancho_caja, alto_caja), pygame.SRCALPHA)
    caja.fill((8, 20, 15, 230))
    superficie.blit(caja, (x0, y0))
    pygame.draw.rect(superficie, (60, 120, 85), (x0, y0, ancho_caja, alto_caja), 1)
    titulo = fuente.render("CONTROLES", True, (255, 210, 75))
    superficie.blit(titulo, (x0 + ancho_caja // 2 - titulo.get_width() // 2, y0 + 12))
    for i, (tecla, accion) in enumerate(lineas):
        y = y0 + 44 + i * 22
        superficie.blit(fuente.render(tecla, True, (215, 240, 225)), (x0 + 20, y))
        superficie.blit(fuente.render(accion, True, (150, 200, 170)), (x0 + 280, y))

def a_local(punto):
    norte = (punto["lat"] - lat0) * 60
    este = (punto["lon"] - lon0) * 60 * math.cos(math.radians(lat0))
    a = math.radians(-LEJR["declinacion_mag_deg"])
    return este * math.cos(a) + norte * math.sin(a), -este * math.sin(a) + norte * math.cos(a)

umbral_x, umbral_y = a_local(pista["umbral"])
final_pista_x, final_pista_y = a_local(contraria["umbral"])
rumbo_pista = math.degrees(math.atan2(final_pista_x - umbral_x, final_pista_y - umbral_y)) % 360
longitud_eje_mn = 20

dir_x = math.sin(math.radians(rumbo_pista))
dir_y = math.cos(math.radians(rumbo_pista))

inicio_eje_x = umbral_x - dir_x * longitud_eje_mn
inicio_eje_y = umbral_y - dir_y * longitud_eje_mn

fijos_local = {n: a_local(LEJR["fijos"][n]) for n in ("XETAN", "JRZ", "ARSAS")}
fijos_local["IF"] = a_local(LEJR["ils_z_20"]["IF"])
fijos_local["FAP"] = a_local(LEJR["ils_z_20"]["FAP"])
#Motor creador de aeronaves dados el numeroi de las mismas y el tiempo de separación entre cada una de ellas. Se crean en el borde del radar.
numero_de_aeronaves, modo_realista = mostrar_menu()
continuo = numero_de_aeronaves is None
total_aviones = numero_de_aeronaves
if continuo:
    numero_de_aeronaves = 3
elevacion_aeropuerto = 93
if modo_realista:
    margen_distancia = 0.6
    margen_altitud = elevacion_aeropuerto + 300
else:
    margen_distancia = 1.5
    margen_altitud = 1000
margen_velocidad = 150
margen_rumbo = 15
tiempo_entre_apariciones=150
aeronaves=[]
for i in range(numero_de_aeronaves):
    aeronaves.append(crear_aeronave_aleatoria(radio_espacio_aereo_mn, i*tiempo_entre_apariciones))
proxima_aparicion = numero_de_aeronaves * tiempo_entre_apariciones
angulo_barrido = 0
aeronave_seleccionada= None
modo_entrada = None
texto_entrada = ""
tiempo_simulado = 0
ejecutando = True
aterrizados=0
penalizaciones=0
conflictos_previos=set()
viento = Viento("20015KT")
rosa = crear_rosa(45)
aguja = crear_aguja(45)
panel_abierto = True
ancho_actual = ancho_radar + ancho_panel
velocidad_panel = 40
boton_panel = pygame.Rect(ancho_radar - 22, alto // 2 - 30, 22, 60)
boton_info = pygame.Rect(ancho_radar - 36, alto - 60, 24, 24)
directos={}
app={}
boton_todos = pygame.Rect(ancho_radar + 10, alto - 46, ancho_panel - 20, 34)
llegadas = Secuencia(app, directos, "ARSAS",fijos_local["ARSAS"], (umbral_x, umbral_y), (dir_x, dir_y),rumbo_con_deriva)
pausa = False
fin_partida = False

while ejecutando:
    paso = 0 if pausa else factor_tiempo / 60
    tiempo_simulado = tiempo_simulado + paso
    if continuo and not pausa and not llegadas.activa and tiempo_simulado >= proxima_aparicion:
        aeronaves.append(crear_aeronave_aleatoria(radio_espacio_aereo_mn, tiempo_simulado))
        proxima_aparicion = proxima_aparicion + tiempo_entre_apariciones
    activas=[]
    for aeronave in aeronaves:
        if tiempo_simulado >= aeronave.t_entrada:
            activas.append(aeronave)
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            ejecutando = False

        if evento.type == pygame.MOUSEWHEEL:
            zoom = min(6.0, max(1.0, zoom * 1.15 ** evento.y))
            escala = escala_base * zoom
            radio_pixeles = radio_espacio_aereo_mn * escala
            estela.fill((0, 0, 0, 0))
            fondo_listo = None

        if evento.type == pygame.MOUSEBUTTONDOWN:
            mouse_x, mouse_y = evento.pos
            if boton_info.collidepoint(evento.pos):
                pausa = not pausa
            elif boton_panel.collidepoint(evento.pos):
                panel_abierto = not panel_abierto
            elif mouse_x >= ancho_radar:
                if boton_todos.collidepoint(evento.pos):
                    if llegadas.activa:
                        retraso = llegadas.desactivar(aeronaves, tiempo_simulado)
                        proxima_aparicion += retraso
                    else:
                        llegadas.activar(aeronaves, tiempo_simulado)
            elif mouse_x >= ancho_radar:
                if boton_todos.collidepoint(evento.pos):
                    if llegadas.activa:
                        retraso = llegadas.desactivar(aeronaves, tiempo_simulado)
                        proxima_aparicion += retraso
                    else:
                        llegadas.activar(aeronaves, tiempo_simulado)
                for i, aeronave in enumerate(activas):
                    y_fila = 20 + i * 30
                    if rect_boton_app(i).collidepoint(evento.pos):
                        if aeronave in app:
                            app.pop(aeronave)
                        else:
                            app[aeronave] = "armado"
                            directos.pop(aeronave, None)
                        break
                    if y_fila - 5 <= mouse_y <= y_fila + 19:
                        if aeronave_seleccionada == aeronave:
                            aeronave_seleccionada = None
                        else:
                            aeronave_seleccionada = aeronave
                        break
            else:
                # Clic en el radar
                click_en_aeronave = False
                for aeronave in activas:
                    pixel_x, pixel_y = convertir_a_pixeles(aeronave.x, aeronave.y, ancho_radar, alto, escala)
                    distancia = math.sqrt((mouse_x - pixel_x) ** 2 + (mouse_y - pixel_y) ** 2)
                    if distancia < 10:
                        click_en_aeronave = True
                        if aeronave_seleccionada == aeronave:
                            aeronave_seleccionada = None
                        else:
                            aeronave_seleccionada = aeronave
                            modo_entrada = None
                            texto_entrada = ""
                        break
                if not click_en_aeronave:
                    punto_tocado = None
                    if aeronave_seleccionada is not None:
                        for nombre, (fx, fy) in fijos_local.items():
                            px, py = convertir_a_pixeles(fx, fy, ancho_radar, alto, escala)
                            if math.sqrt((mouse_x - px) ** 2 + (mouse_y - py) ** 2) < 14:
                                punto_tocado = nombre
                    if punto_tocado is not None:
                        directos[aeronave_seleccionada] = punto_tocado
                    else:
                        aeronave_seleccionada = None
                        modo_entrada = None
                        texto_entrada = ""
        if evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_TAB:
                panel_abierto = not panel_abierto
            if modo_entrada is None:
                if evento.key == pygame.K_w and not viento.vrb:
                    viento.variable = not viento.variable
                elif evento.key == pygame.K_m:
                    mapa_visible = not mapa_visible
                elif evento.key == pygame.K_r:
                    viento = Viento(viento_aleatorio(), viento.variable)
                elif evento.key == pygame.K_SPACE:
                    pausa = not pausa
                elif evento.key == pygame.K_q:
                    fin_partida = True
                    ejecutando = False
                elif evento.unicode == "+":
                    factor_tiempo = min(factor_tiempo + 1, 20)
                elif evento.unicode == "-":
                    factor_tiempo = max(factor_tiempo - 1, 1)
            if aeronave_seleccionada is not None:
                if modo_entrada is None:
                    if evento.key == pygame.K_ESCAPE:
                        if aeronave_seleccionada in directos or aeronave_seleccionada in app:
                            directos.pop(aeronave_seleccionada, None)
                            app.pop(aeronave_seleccionada, None)
                            aeronave_seleccionada.cambiar_rumbo(round(aeronave_seleccionada.rumbo))
                        else:
                            aeronave_seleccionada = None
                    elif evento.key== pygame.K_h:
                        modo_entrada ="rumbo"
                        texto_entrada = ""
                    elif evento.key== pygame.K_v:
                        modo_entrada="velocidad"
                        texto_entrada=""
                    elif evento.key== pygame.K_a:
                        modo_entrada="altitud"
                        texto_entrada=""
                    elif evento.key==pygame.K_p:
                        app[aeronave_seleccionada] = "armado"
                        directos.pop(aeronave_seleccionada, None)

                else:
                    
                    if evento.key == pygame.K_RETURN or evento.key == pygame.K_KP_ENTER:
                        if texto_entrada != "":
                            if modo_entrada=="rumbo":
                                aeronave_seleccionada.cambiar_rumbo(int(texto_entrada))
                                directos.pop(aeronave_seleccionada, None)
                                app.pop(aeronave_seleccionada, None)
                            elif modo_entrada=="velocidad":
                                aeronave_seleccionada.cambiar_velocidad(int(texto_entrada))
                            elif modo_entrada=="altitud":
                                aeronave_seleccionada.cambiar_altitud(int(texto_entrada))
                        modo_entrada = None
                        texto_entrada = ""
                    elif evento.key == pygame.K_BACKSPACE:
                        texto_entrada = texto_entrada[:-1]
                    elif evento.key == pygame.K_ESCAPE:
                        modo_entrada = None
                        texto_entrada = ""
                    elif evento.unicode.isdigit():
                        texto_entrada = texto_entrada + evento.unicode
    estela.fill((0, 0, 0, 4), special_flags=pygame.BLEND_RGBA_SUB)
    if panel_abierto:
        ancho_actual = min(ancho_actual + velocidad_panel, ancho_radar + ancho_panel)
    else:
        ancho_actual = max(ancho_actual - velocidad_panel, ancho_radar)
    if pantalla.get_width() != ancho_actual:
        pantalla = pygame.display.set_mode((ancho_actual, alto))
    x_panel = ancho_radar
    viento.actualizar(paso)
    llegadas.actualizar(aeronaves)
    for aeronave in activas:
        if aeronave in directos:
            fx, fy = fijos_local[directos[aeronave]]
            dx = fx - aeronave.x
            dy = fy - aeronave.y
            if math.sqrt(dx ** 2 + dy ** 2) < 0.5:
                del directos[aeronave]
            else:
                rumbo_al_punto = math.degrees(math.atan2(dx, dy)) % 360
                aeronave.cambiar_rumbo(rumbo_con_deriva(rumbo_al_punto,aeronave))
        if aeronave in app:
            ux = aeronave.x - umbral_x
            uy = aeronave.y - umbral_y
            d_final = -(ux * dir_x + uy * dir_y)
            lateral = ux * dir_y - uy * dir_x
            if app[aeronave] == "armado":
                if aeronave.altitud_objetivo > 3000:
                    aeronave.cambiar_altitud(3000)
                if aeronave.velocidad_objetivo > 180:
                    aeronave.cambiar_velocidad(180)
                dif = (rumbo_pista - aeronave.rumbo + 180) % 360 - 180
                if 0 < d_final < 25 and abs(lateral) < 2.0 and abs(dif) <= 100:
                    app[aeronave] = "localizador"
                    directos.pop(aeronave, None)
                elif d_final < 6 or aeronave in directos:
                    if aeronave not in directos:
                        directos[aeronave] = "ARSAS"
                else:
                    directos.pop(aeronave, None)
                    d_objetivo = max(12, d_final - abs(lateral) / math.tan(math.radians(30)))
                    objetivo_x = umbral_x - dir_x * d_objetivo
                    objetivo_y = umbral_y - dir_y * d_objetivo
                    rumbo_obj = math.degrees(math.atan2(objetivo_x - aeronave.x, objetivo_y - aeronave.y)) % 360
                    if abs((rumbo_obj - aeronave.rumbo + 180) % 360 - 180) > 150:
                        aeronave.cambiar_rumbo((aeronave.rumbo + 90) % 360)
                    else:
                        aeronave.cambiar_rumbo(rumbo_con_deriva(rumbo_obj, aeronave))
            if aeronave in app and app[aeronave] in ("localizador", "senda"):
                rumbo_cmd = (rumbo_pista - max(-30, min(30, lateral * 15))) % 360
                aeronave.cambiar_rumbo(rumbo_con_deriva(rumbo_cmd, aeronave))
                altura_senda = 145 + d_final * 318.4
                if altura_senda - 50 <= aeronave.altitud <= altura_senda + 150:
                    app[aeronave] = "senda"
                if app[aeronave] == "senda":
                    aeronave.cambiar_altitud(max(0, round(altura_senda)))
                if d_final > 11:
                    velocidad_app = 180
                elif d_final > 5.7:
                    velocidad_app = 160
                else:
                    velocidad_app = 140
                if aeronave.velocidad_objetivo > velocidad_app:
                    aeronave.cambiar_velocidad(velocidad_app)
            if aeronave in app and d_final < -1 and app[aeronave] != "armado":                
                del app[aeronave]
        aeronave.mover(paso, viento.vector())
        pixel_x, pixel_y = convertir_a_pixeles(aeronave.x, aeronave.y, ancho_radar, alto, escala)
        pygame.draw.circle(estela, (215, 240, 225), (pixel_x, pixel_y), 5)

    #eliminar aeronaves que se salgan del radar

    #eliminar aeronaves que se salgan del radar
    for aeronave in activas:
            distancia_centro = math.sqrt(aeronave.x ** 2 + aeronave.y ** 2)
            if distancia_centro > radio_espacio_aereo_mn + 1:
                aeronaves.remove(aeronave)
                penalizaciones= penalizaciones + 1
                if aeronave == aeronave_seleccionada:
                    aeronave_seleccionada = None
                    modo_entrada = None
                    texto_entrada = ""
    for aeronave in activas:
        distancia_umbral = calcular_distancia(aeronave.x, aeronave.y, umbral_x, umbral_y)
        diferencia_rumbo = abs(aeronave.rumbo - rumbo_pista) % 360
        if diferencia_rumbo > 180:
            diferencia_rumbo = 360 - diferencia_rumbo
        if distancia_umbral < margen_distancia and aeronave.altitud <= margen_altitud and aeronave.velocidad <= margen_velocidad and diferencia_rumbo <= margen_rumbo:
            aeronaves.remove(aeronave)
            aterrizados = aterrizados + 1
            if aeronave == aeronave_seleccionada:
                aeronave_seleccionada = None
                modo_entrada = None
                texto_entrada = ""
    if len(aeronaves) == 0 and (not continuo or llegadas.activa):
        fin_partida = True
        ejecutando = False
        
    en_conflicto = []
    conflictos_ahora = set()
    for i in range(len(activas)):
        for j in range(i + 1, len(activas)):
            a = activas[i]
            b = activas[j]
            d = calcular_distancia(a.x, a.y, b.x, b.y)
            dif_altitud = abs(a.altitud - b.altitud)
            if d < 3 and dif_altitud < 1000:
                en_conflicto.append(a)
                en_conflicto.append(b)
                conflictos_ahora.add((a.indicativo, b.indicativo))

    nuevos = conflictos_ahora - conflictos_previos
    penalizaciones = penalizaciones + len(nuevos)
    conflictos_previos = conflictos_ahora    

    angulo_barrido = angulo_barrido + 0.5
    if angulo_barrido >= 360:
        angulo_barrido = angulo_barrido - 360
    angulo_radianes = math.radians(angulo_barrido)
    punto_final_x = ancho_radar // 2 + radio_pixeles * math.sin(angulo_radianes)
    punto_final_y = alto // 2 - radio_pixeles * math.cos(angulo_radianes)
    pygame.draw.line(estela, (30, 90, 55), (ancho_radar // 2, alto // 2), (punto_final_x, punto_final_y), 4)

    pantalla.fill(color_fondo, (0, 0, ancho_radar, alto))
    if mapa_visible:
        if fondo_listo is None:
            fondo_listo = preparar_fondo()
        pantalla.blit(fondo_listo, (0, 0))
    pantalla.blit(estela, (0, 0))

    centro = (ancho_radar // 2, alto // 2)
    pygame.draw.circle(pantalla, (31, 90, 55), centro, radio_pixeles, 1)
    for distancia_anillo in (10, 20, 30):
        pygame.draw.circle(pantalla, (20, 56, 35), centro, distancia_anillo * escala, 1)
    pygame.draw.line(pantalla, (16, 40, 27), (centro[0] - radio_pixeles, centro[1]), (centro[0] + radio_pixeles, centro[1]), 1)
    pygame.draw.line(pantalla, (16, 40, 27), (centro[0], centro[1] - radio_pixeles), (centro[0], centro[1] + radio_pixeles), 1)

    px_umbral = convertir_a_pixeles(umbral_x, umbral_y, ancho_radar, alto, escala)
    px_final = convertir_a_pixeles(final_pista_x, final_pista_y, ancho_radar, alto, escala)
    px_inicio_eje = convertir_a_pixeles(inicio_eje_x, inicio_eje_y, ancho_radar, alto, escala)

    pygame.draw.line(pantalla, (79, 209, 127), px_inicio_eje, px_umbral, 1)
    pygame.draw.line(pantalla, (215, 240, 225), px_umbral, px_final, 6)
    for nombre, (fx, fy) in fijos_local.items():
        px, py = convertir_a_pixeles(fx, fy, ancho_radar, alto, escala)
        pygame.draw.polygon(pantalla, (111, 191, 138), [(px, py - 5), (px - 4, py + 3), (px + 4, py + 3)], 1)
        pantalla.blit(fuente.render(nombre, True, (111, 191, 138)), (px + 7, py - 6))
    if llegadas.activa:
        puntos_h = [convertir_a_pixeles(x_h, y_h, ancho_radar, alto, escala) for x_h, y_h in llegadas.hipodromo()]
        for i in range(len(puntos_h)):
            linea_discontinua(pantalla, (90, 200, 255), puntos_h[i - 1], puntos_h[i], 6, 4)
        for x_f, y_f, rumbo_f in llegadas.flechas():
            fx_p, fy_p = convertir_a_pixeles(x_f, y_f, ancho_radar, alto, escala)
            ux_f = math.sin(math.radians(rumbo_f))
            uy_f = -math.cos(math.radians(rumbo_f))
            pygame.draw.polygon(pantalla, (90, 200, 255), [(fx_p + ux_f * 7, fy_p + uy_f * 7), (fx_p - ux_f * 5 - uy_f * 5, fy_p - uy_f * 5 + ux_f * 5), (fx_p - ux_f * 5 + uy_f * 5, fy_p - uy_f * 5 - ux_f * 5)])
        texto_h = fuente.render(llegadas.etiqueta(), True, (90, 200, 255))
        pantalla.blit(texto_h, (min(puntos_h[0][0] + 10, ancho_radar - texto_h.get_width() - 5), puntos_h[0][1] + 8))

    for aeronave in activas:
        pixel_x, pixel_y = convertir_a_pixeles(aeronave.x, aeronave.y, ancho_radar, alto, escala)
        if aeronave in en_conflicto:
            color_aeronave = (255, 107, 90)
            pygame.draw.circle(pantalla, (255, 107, 90), (pixel_x, pixel_y), 14, 2)
        else:
            color_aeronave = (215, 240, 225)
        if aeronave == aeronave_seleccionada:
            pygame.draw.circle(pantalla, (255, 210, 75), (pixel_x, pixel_y), 10, 2)
        if aeronave in directos:
            fx, fy = fijos_local[directos[aeronave]]
            linea_discontinua(pantalla, (255, 210, 75), (pixel_x, pixel_y), convertir_a_pixeles(fx, fy, ancho_radar, alto, escala))
        linea1 = fuente.render(f"{aeronave.indicativo} {aeronave.tipo}", True, color_aeronave)
        linea2 = fuente.render(f"FL{aeronave.altitud / 100:.0f}  {aeronave.velocidad:.0f}/{aeronave.gs:.0f}", True, color_aeronave)
        pantalla.blit(linea1, (pixel_x + 10, pixel_y - 6))
        pantalla.blit(linea2, (pixel_x + 10, pixel_y + 8))
        if aeronave in app:
            texto_app = {"armado": "APP", "localizador": "LOC", "senda": "LOC GS"}[app[aeronave]]
            pantalla.blit(fuente.render(texto_app, True, (255, 210, 75)), (pixel_x + 10, pixel_y + 22))   

    texto_contador = fuente.render(f"Aterrizados: {aterrizados}" + ("" if continuo else f"/{total_aviones}"), True, (215, 240, 225))   
    pantalla.blit(texto_contador, (ancho_radar - 190, 10))
    texto_penal = fuente.render(f"Penalizaciones: {penalizaciones}", True, (255, 138, 122))
    pantalla.blit(texto_penal, (ancho_radar - 190, 28))

    pygame.draw.rect(pantalla, (10, 20, 15), (x_panel, 0, ancho_panel, alto))

    # Una fila por aeronave
    for i, aeronave in enumerate(activas):
        y_fila = 20 + i * 30
        if round(aeronave.rumbo) != round(aeronave.rumbo_objetivo):
            texto_rumbo = f"{aeronave.rumbo:.0f}>{aeronave.rumbo_objetivo:.0f}"
        else:
            texto_rumbo = f"{aeronave.rumbo:.0f}"
        linea = f"{aeronave.indicativo} {aeronave.tipo}  HDG {texto_rumbo}  {aeronave.velocidad:.0f}/{aeronave.gs:.0f}  FL{aeronave.altitud / 100:.0f}"
        if aeronave == aeronave_seleccionada:
            pygame.draw.rect(pantalla, (70, 70, 20), (x_panel + 5, y_fila - 5, ancho_panel - 10, 24))
            color_texto = (255, 255, 0)
        elif aeronave in en_conflicto:
            color_texto = (255, 138, 122)
        else:
            color_texto = (255, 255, 255)

        texto_fila = fuente.render(linea, True, color_texto)
        pantalla.blit(texto_fila, (x_panel + 10, y_fila))
        boton_fila = rect_boton_app(i)
        pygame.draw.rect(pantalla, (40, 90, 50) if aeronave in app else (25, 45, 35), boton_fila)
        pygame.draw.rect(pantalla, (111, 191, 138), boton_fila, 1)
        texto_boton = fuente.render("APP", True, (255, 210, 75) if aeronave in app else (200, 220, 205))
        pantalla.blit(texto_boton, (boton_fila.centerx - texto_boton.get_width() // 2, boton_fila.centery - texto_boton.get_height() // 2))
        y_separador = y_fila + 22
        pygame.draw.line(pantalla, (80, 80, 90), (x_panel + 5, y_separador), (x_panel + ancho_panel - 5, y_separador), 1)

    pygame.draw.rect(pantalla, (40, 90, 50) if llegadas.activa else (25, 45, 35), boton_todos)
    pygame.draw.rect(pantalla, (111, 191, 138), boton_todos, 1)
    texto_todos = fuente.render("SECUENCIA ACTIVA" if llegadas.activa else "ATERRIZAR TODOS", True, (255, 210, 75) if llegadas.activa else (200, 220, 205))
    pantalla.blit(texto_todos, (boton_todos.centerx - texto_todos.get_width() // 2, boton_todos.centery - texto_todos.get_height() // 2))    

    if aeronave_seleccionada is not None:
        d_umbral = calcular_distancia(aeronave_seleccionada.x, aeronave_seleccionada.y, umbral_x, umbral_y)
        texto_d=fuente.render(f"Distancia a umbral: {d_umbral:.1f} mn", True, (215, 240, 225))
        pantalla.blit(texto_d,(10, alto-50))                                                                       
    if modo_entrada is not None:
        texto_modo=fuente.render(f"{modo_entrada.upper()}: {texto_entrada}", True, (255, 255, 0))
        pantalla.blit(texto_modo,(10,10))
    modo_viento = "variable" if viento.variable else "fijo"
    texto_v = fuente.render(f"Viento {viento.texto()}  {modo_viento}", True, (215, 240, 225))
    pantalla.blit(texto_v, (10, alto - 30))
    texto_t = fuente.render(f"Tiempo x{factor_tiempo}", True, (215, 240, 225))
    pantalla.blit(texto_t, (10, alto - 70))
    if pausa:
        texto_pausa = fuente.render("PAUSA  (barra espaciadora para continuar)", True, (255, 210, 75))
        pantalla.blit(texto_pausa, (ancho_radar // 2 - texto_pausa.get_width() // 2, 10))
        dibujar_ayuda(pantalla, ancho_radar, alto)
    if mapa_visible:
        atribucion = fuente_atr.render("Mapa: IGN CC BY 4.0 | OpenStreetMap contributors", True, (120, 140, 125))
        pantalla.blit(atribucion, (ancho_radar - atribucion.get_width() - 30, alto - 16))
    dibujar_brujula(pantalla, rosa, aguja, 70, 95, None if viento.vrb else viento.direccion)
    pygame.draw.circle(pantalla, (25, 45, 35), boton_info.center, 12)
    pygame.draw.circle(pantalla, (111, 191, 138), boton_info.center, 12, 1)
    texto_i = fuente.render("i", True, (215, 240, 225))
    pantalla.blit(texto_i, (boton_info.centerx - texto_i.get_width() // 2, boton_info.centery - texto_i.get_height() // 2))
    pygame.draw.rect(pantalla, (10, 20, 15), boton_panel)
    pygame.draw.rect(pantalla, (60, 120, 85), boton_panel, 1)  
    flecha_panel = fuente.render(">" if panel_abierto else "<", True, (111, 191, 138))
    pantalla.blit(flecha_panel, (boton_panel.x + 7, boton_panel.centery - flecha_panel.get_height() // 2))
    pygame.display.flip()
    reloj.tick(60)

if fin_partida:
    pantalla_final(aterrizados, penalizaciones, total_aviones)
pygame.quit()