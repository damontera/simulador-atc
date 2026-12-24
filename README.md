# Simulador ATC

Simulador de control de aproximación del aeropuerto de Jerez (LEJR), escrito en Python con pygame. Diriges con órdenes de rumbo, velocidad y altitud a las aeronaves que llegan al radar y las aterrizas en la pista 20.

Incluye atmósfera estándar con conversión de IAS a TAS, viento con corrección de deriva, guiado ILS automático, llegada en secuencia con espera sobre ARSAS y un mapa de fondo con relieve.

## Instalación
    pip install pygame
    python radar.py

## Controles
Pausa con espacio o con el botón i para ver todos los controles.

## Memoria técnica
Las ecuaciones, los datos y la validación están en `docs/memoria.pdf`.

## Datos y licencias
Datos de Jerez del AIP de España. Mapa con datos del IGN, CC BY 4.0, y de OpenStreetMap, ODbL. Proyecto educativo, no apto para navegación ni para uso operativo.