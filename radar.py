import math
import pygame
from simulacion import Aeronave, crear_aeronave_aleatoria

pygame.init()


ancho_radar= 800
ancho_panel=300 #para añadir panel lateral en el que se verán las aeronaves 
ancho = ancho_radar +ancho_panel
alto = 600
radio_espacio_aereo_mn = 40
factor_tiempo = 10

pantalla = pygame.display.set_mode((ancho, alto))
pygame.display.set_caption("Radar ATC")
fuente = pygame.font.Font(None, 20)
reloj = pygame.time.Clock()
fundido = pygame.Surface((ancho, alto))
fundido.set_alpha(10)
fundido.fill((0, 0, 0))

escala =alto/(2*radio_espacio_aereo_mn)
radio_pixeles = radio_espacio_aereo_mn * escala

def convertir_a_pixeles(x, y, ancho, alto, escala):
    pixel_x = ancho // 2 + (x * escala)
    pixel_y = alto // 2 - (y * escala)
    return pixel_x, pixel_y
#Motor creador de aeronaves dados el numeroi de las mismas y el tiempo de separación entre cada una de ellas. Se crean en el borde del radar.
numero_de_aeronaves=10
tiempo_entre_apariciones=150
aeronaves=[]
for i in range(numero_de_aeronaves):
    aeronaves.append(crear_aeronave_aleatoria(radio_espacio_aereo_mn, i*tiempo_entre_apariciones))

angulo_barrido = 0
aeronave_seleccionada= None
modo_entrada = None
texto_entrada = ""
tiempo_simulado = 0
ejecutando = True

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



    pantalla.blit(fundido, (0, 0))


    for aeronave in activas:
        aeronave.mover(factor_tiempo/ 60)
        pixel_x, pixel_y = convertir_a_pixeles(aeronave.x, aeronave.y, ancho_radar, alto, escala)
        pygame.draw.circle(pantalla, (255, 255, 255), (pixel_x, pixel_y), 5)

        if aeronave==aeronave_seleccionada:
            pygame.draw.circle(pantalla, (255, 255, 0), (pixel_x, pixel_y), 10, 2)

        texto = fuente.render(f"{aeronave.indicativo} FL{aeronave.altitud / 100:.0f}", True, (255, 255, 255))
        pantalla.blit(texto, (pixel_x + 10, pixel_y))
    for aeronave in activas:
            distancia_centro = math.sqrt(aeronave.x ** 2 + aeronave.y ** 2)
            if distancia_centro > radio_espacio_aereo_mn + 1:
                aeronaves.remove(aeronave)
                if aeronave == aeronave_seleccionada:
                    aeronave_seleccionada = None
                    modo_entrada = None
                    texto_entrada = ""

    pygame.draw.circle(pantalla, (0, 100, 0), (ancho_radar // 2, alto // 2), radio_pixeles, 1)

    dimension_aeropuerto=20
    x_aeropuerto=ancho_radar//2 - dimension_aeropuerto/2
    y_aeropuerto= alto//2 - dimension_aeropuerto/2
    pygame.draw.rect(pantalla,(0,0,255),(x_aeropuerto, y_aeropuerto, dimension_aeropuerto, dimension_aeropuerto))

    angulo_barrido = angulo_barrido + 0.5

    if angulo_barrido >= 360:
        angulo_barrido = angulo_barrido - 360

    angulo_radianes = math.radians(angulo_barrido)
    punto_final_x = ancho_radar // 2 + radio_pixeles * math.sin(angulo_radianes)
    punto_final_y = alto // 2 - radio_pixeles * math.cos(angulo_radianes)

    pygame.draw.line(pantalla, (0, 150, 0), (ancho_radar // 2, alto // 2), (punto_final_x, punto_final_y), 4)
    # Panel lateral: fondo sólido para tapar la estela del fundido
    pygame.draw.rect(pantalla, (50, 50, 60), (ancho_radar, 0, ancho_panel, alto))

    # Una fila por aeronave
    for i, aeronave in enumerate(activas):
        y_fila = 20 + i * 30
        linea = f"{aeronave.indicativo}  HDG {aeronave.rumbo:.0f}  {aeronave.velocidad:.0f}kt  FL{aeronave.altitud / 100:.0f}"

        if aeronave == aeronave_seleccionada:
            pygame.draw.rect(pantalla, (70, 70, 20), (ancho_radar + 5, y_fila - 5, ancho_panel - 10, 24))
            color_texto = (255, 255, 0)
        else:
            color_texto = (255, 255, 255)

        texto_fila = fuente.render(linea, True, color_texto)
        pantalla.blit(texto_fila, (ancho_radar + 10, y_fila))
        y_separador = y_fila + 22
        pygame.draw.line(pantalla, (80, 80, 90), (ancho_radar + 5, y_separador), (ancho - 5, y_separador), 1)

    if modo_entrada is not None:
        texto_modo=fuente.render(f"{modo_entrada.upper()}: {texto_entrada}", True, (255, 255, 0))
        pantalla.blit(texto_modo,(10,10))
        
    pygame.display.flip()
    reloj.tick(60)

pygame.quit()