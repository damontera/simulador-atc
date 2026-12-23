import math
import pygame
from catalogo_tipos import CATALOGO_TIPOS
from aeropuertos import LEJR
from simulacion import Aeronave, crear_aeronave_aleatoria
from viento import leer_metar


pygame.init()


ancho_radar= 800
ancho_panel=380
ancho = ancho_radar +ancho_panel
alto = 600
radio_espacio_aereo_mn = 40
factor_tiempo = 10

pantalla = pygame.display.set_mode((ancho, alto))
pygame.display.set_caption("Radar ATC")
fuente = pygame.font.Font(None, 20)
reloj = pygame.time.Clock()
color_fondo = (7, 13, 10)
fundido = pygame.Surface((ancho_radar, alto))
fundido.set_alpha(10)
fundido.fill(color_fondo)

estela = pygame.Surface((ancho_radar, alto))
estela.fill(color_fondo)

escala =alto/(2*radio_espacio_aereo_mn)
radio_pixeles = radio_espacio_aereo_mn * escala

def convertir_a_pixeles(x, y, ancho, alto, escala):
    pixel_x = ancho // 2 + (x * escala)
    pixel_y = alto // 2 - (y * escala)
    return pixel_x, pixel_y
def calcular_distancia(x1, y1, x2, y2):
    return math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)
pista = LEJR["pistas"]["20"]
contraria = LEJR["pistas"]["02"]
lat0 = (pista["umbral"]["lat"] + contraria["umbral"]["lat"]) / 2
lon0 = (pista["umbral"]["lon"] + contraria["umbral"]["lon"]) / 2

def a_local(punto):
    norte = (punto["lat"] - lat0) * 60
    este = (punto["lon"] - lon0) * 60 * math.cos(math.radians(lat0))
    a = math.radians(-LEJR["declinacion_mag_deg"])
    return este * math.cos(a) + norte * math.sin(a), -este * math.sin(a) + norte * math.cos(a)

umbral_x, umbral_y = a_local(pista["umbral"])
final_pista_x, final_pista_y = a_local(contraria["umbral"])
rumbo_pista = math.degrees(math.atan2(final_pista_x - umbral_x, final_pista_y - umbral_y)) % 360
longitud_eje_mn = 15

dir_x = math.sin(math.radians(rumbo_pista))
dir_y = math.cos(math.radians(rumbo_pista))

inicio_eje_x = umbral_x - dir_x * longitud_eje_mn
inicio_eje_y = umbral_y - dir_y * longitud_eje_mn

fijos_local = {n: a_local(LEJR["fijos"][n]) for n in ("XETAN", "JRZ", "ARSAS")}

#Motor creador de aeronaves dados el numeroi de las mismas y el tiempo de separación entre cada una de ellas. Se crean en el borde del radar.
numero_de_aeronaves=10
tiempo_entre_apariciones=150
aeronaves=[]
for i in range(numero_de_aeronaves):
    aeronaves.append(crear_aeronave_aleatoria(radio_espacio_aereo_mn, i*tiempo_entre_apariciones))
#lugar de creación de aeronaves
angulo_barrido = 0
aeronave_seleccionada= None
modo_entrada = None
texto_entrada = ""
tiempo_simulado = 0
ejecutando = True
aterrizados=0
penalizaciones=0
conflictos_previos=set()
texto_viento = "20015KT"
datos_viento = leer_metar(texto_viento)
viento = (datos_viento["direccion"], datos_viento["velocidad"])

while ejecutando:
    tiempo_simulado = tiempo_simulado + factor_tiempo / 60
    activas=[]
    for aeronave in aeronaves:
        if tiempo_simulado >= aeronave.t_entrada:
            activas.append(aeronave)
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            ejecutando = False

        if evento.type == pygame.MOUSEBUTTONDOWN:
            mouse_x, mouse_y = evento.pos

            if mouse_x >= ancho_radar:
                # Clic en el panel lateral
                for i, aeronave in enumerate(activas):
                    y_fila = 20 + i * 30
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
                    aeronave_seleccionada = None
                    modo_entrada = None
                    texto_entrada = ""
        if evento.type == pygame.KEYDOWN: 
            if aeronave_seleccionada is not None:
                if modo_entrada is None:
                    if evento.key == pygame.K_ESCAPE:
                            aeronave_seleccionada = None                   
                    elif evento.key== pygame.K_h:
                        modo_entrada ="rumbo"
                        texto_entrada = ""
                    elif evento.key== pygame.K_v:
                        modo_entrada="velocidad"
                        texto_entrada=""
                    elif evento.key==pygame.K_a:
                        modo_entrada="altitud"
                        texto_entrada=""

                else:
                    
                    if evento.key == pygame.K_RETURN or evento.key == pygame.K_KP_ENTER:
                        if texto_entrada != "":
                            if modo_entrada=="rumbo":
                                aeronave_seleccionada.cambiar_rumbo(int(texto_entrada))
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



    estela.blit(fundido, (0, 0))


    for aeronave in activas:
        aeronave.mover(factor_tiempo / 60, viento)
        pixel_x, pixel_y = convertir_a_pixeles(aeronave.x, aeronave.y, ancho_radar, alto, escala)
        pygame.draw.circle(estela, (215, 240, 225), (pixel_x, pixel_y), 5)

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
        if distancia_umbral < 1.5 and aeronave.altitud <= 1000 and aeronave.velocidad <= 150 and diferencia_rumbo <= 15:
            aeronaves.remove(aeronave)
            aterrizados = aterrizados + 1
            if aeronave == aeronave_seleccionada:
                aeronave_seleccionada = None
                modo_entrada = None
                texto_entrada = ""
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
    etiqueta = fuente.render("LEJR", True, (111, 191, 138))
    pantalla.blit(etiqueta, (centro[0] + 14, centro[1] + 10))

    for aeronave in activas:
        pixel_x, pixel_y = convertir_a_pixeles(aeronave.x, aeronave.y, ancho_radar, alto, escala)
        if aeronave in en_conflicto:
            color_aeronave = (255, 107, 90)
            pygame.draw.circle(pantalla, (255, 107, 90), (pixel_x, pixel_y), 14, 2)
        else:
            color_aeronave = (215, 240, 225)
        if aeronave == aeronave_seleccionada:
            pygame.draw.circle(pantalla, (255, 210, 75), (pixel_x, pixel_y), 10, 2)
        linea1 = fuente.render(f"{aeronave.indicativo} {aeronave.tipo}", True, color_aeronave)
        linea2 = fuente.render(f"FL{aeronave.altitud / 100:.0f}  {aeronave.velocidad:.0f}/{aeronave.gs:.0f}", True, color_aeronave)
        pantalla.blit(linea2, (pixel_x + 10, pixel_y + 8))

    texto_contador = fuente.render(f"Aterrizados: {aterrizados}", True, (215, 240, 225))
    pantalla.blit(texto_contador, (ancho_radar - 130, 10))
    texto_penal = fuente.render(f"Penalizaciones: {penalizaciones}", True, (255, 138, 122))
    pantalla.blit(texto_penal, (ancho_radar - 130, 28))

    pygame.draw.rect(pantalla, (10, 20, 15), (ancho_radar, 0, ancho_panel, alto))

    # Una fila por aeronave
    for i, aeronave in enumerate(activas):
        y_fila = 20 + i * 30
        if round(aeronave.rumbo) != round(aeronave.rumbo_objetivo):
            texto_rumbo = f"{aeronave.rumbo:.0f}>{aeronave.rumbo_objetivo:.0f}"
        else:
            texto_rumbo = f"{aeronave.rumbo:.0f}"
        linea = f"{aeronave.indicativo} {aeronave.tipo}  HDG {texto_rumbo}  {aeronave.velocidad:.0f}/{aeronave.gs:.0f}  FL{aeronave.altitud / 100:.0f}"
        if aeronave == aeronave_seleccionada:
            pygame.draw.rect(pantalla, (70, 70, 20), (ancho_radar + 5, y_fila - 5, ancho_panel - 10, 24))
            color_texto = (255, 255, 0)
        elif aeronave in en_conflicto:
            color_texto = (255, 138, 122)
        else:
            color_texto = (255, 255, 255)

        texto_fila = fuente.render(linea, True, color_texto)
        pantalla.blit(texto_fila, (ancho_radar + 10, y_fila))
        y_separador = y_fila + 22
        pygame.draw.line(pantalla, (80, 80, 90), (ancho_radar + 5, y_separador), (ancho - 5, y_separador), 1)
    if aeronave_seleccionada is not None:
        d_umbral = calcular_distancia(aeronave_seleccionada.x, aeronave_seleccionada.y, umbral_x, umbral_y)
        texto_d=fuente.render(f"Distancia a umbral: {d_umbral:.1f} mn", True, (215, 240, 225))
        pantalla.blit(texto_d,(ancho_radar + 10, alto-30))                                                                       
    if modo_entrada is not None:
        texto_modo=fuente.render(f"{modo_entrada.upper()}: {texto_entrada}", True, (255, 255, 0))
        pantalla.blit(texto_modo,(10,10))
    texto_v = fuente.render(f"Viento {texto_viento}", True, (215, 240, 225))
    pantalla.blit(texto_v, (10, alto - 30))        
        
    pygame.display.flip()
    reloj.tick(60)

pygame.quit()