import pygame

pygame.init()

ancho = 800
alto = 600
pantalla = pygame.display.set_mode((ancho, alto))
pygame.display.set_caption("Radar ATC")

reloj = pygame.time.Clock()

ejecutando = True
while ejecutando:
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            ejecutando = False

    pantalla.fill((0, 0, 0))

    pygame.display.flip()
    reloj.tick(60)

pygame.quit()