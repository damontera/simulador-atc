import pygame
from simulacion import Aeronave

pygame.init()

ancho = 800
alto = 600
radio_espacio_aereo_mn = 40
pantalla = pygame.display.set_mode((ancho, alto))
pygame.display.set_caption("Radar ATC")
fuente = pygame.font.Font(None, 20)
reloj = pygame.time.Clock()

escala =alto/(2*radio_espacio_aereo_mn)
print("Escala calculada:", escala)

def convertir_a_pixeles(x, y, ancho, alto, escala):
    pixel_x = ancho // 2 + (x * escala)
    pixel_y = alto // 2 - (y * escala)
    return pixel_x, pixel_y


avion1 = Aeronave(0, 0, 90, 250, 32000, 1500, 1800, "IBE1234")
avion2 = Aeronave(10, 5, 180, 300, 35000, 1500, 1800, "VLG5678")
avion3 = Aeronave(-5, 8, 45, 220, 30000, 1500, 1800, "RYR9012")
aeronaves = [avion1, avion2, avion3]

ejecutando = True
while ejecutando:
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            ejecutando = False

    pantalla.fill((0, 0, 0))

    for aeronave in aeronaves:
        aeronave.mover(1 / 60)
        pixel_x, pixel_y = convertir_a_pixeles(aeronave.x, aeronave.y, ancho, alto, escala)
        pygame.draw.circle(pantalla, (255, 255, 255), (pixel_x, pixel_y), 5)
        texto = fuente.render(f"{aeronave.indicativo} FL{aeronave.altitud / 100:.0f}", True, (255, 255, 255))
        pantalla.blit(texto, (pixel_x + 10, pixel_y))
    dimension_aeropuerto=20
    x_aeropuerto=ancho//2 - dimension_aeropuerto/2
    y_aeropuerto= alto//2 - dimension_aeropuerto/2
    pygame.draw.rect(pantalla,(0,0,255),(x_aeropuerto, y_aeropuerto, dimension_aeropuerto, dimension_aeropuerto))

    pygame.display.flip()
    reloj.tick(60)

pygame.quit()