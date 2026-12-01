import pygame
import sys

pygame.init()

ANCHO = 700
ALTO = 700
pantalla = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("4 EN RAYA")

BLANCO = (255, 255, 255)
AZUL = (30, 90, 180)
ROJO = (230, 50, 50)
AMARILLO = (250, 210, 40)
NEGRO = (20, 20, 20)
GRIS = (180, 180, 180)
VERDE = (40, 150, 80)

fuente = pygame.font.SysFont(None, 42)
fuente_pequena = pygame.font.SysFont(None, 30)

FILAS = 6
COLUMNAS = 7
TAM_CASILLA = 80
INICIO_X = 70
INICIO_Y = 130

tablero = []
for i in range(FILAS):
    fila = []
    for j in range(COLUMNAS):
        fila.append(".")
    tablero.append(fila)

jugador = "X"
ganador = "."
empate = False


def dibujar_tablero():
    pantalla.fill(BLANCO)

    titulo = fuente.render("4 EN RAYA", True, NEGRO)
    pantalla.blit(titulo, (ANCHO // 2 - titulo.get_width() // 2, 25))

    if ganador == "X":
        mensaje = "¡Gana el Jugador 1!"
        color_mensaje = ROJO
    elif ganador == "O":
        mensaje = "¡Gana el Jugador 2!"
        color_mensaje = AMARILLO
    elif empate:
        mensaje = "¡Empate!"
        color_mensaje = NEGRO
    elif jugador == "X":
        mensaje = "Turno: Jugador 1 (X)"
        color_mensaje = ROJO
    else:
        mensaje = "Turno: Jugador 2 (O)"
        color_mensaje = (180, 140, 0)

    texto = fuente_pequena.render(mensaje, True, color_mensaje)
    pantalla.blit(texto, (ANCHO // 2 - texto.get_width() // 2, 85))

    pygame.draw.rect(
        pantalla, AZUL,
        (INICIO_X, INICIO_Y, COLUMNAS * TAM_CASILLA, FILAS * TAM_CASILLA)
    )

    for i in range(FILAS):
        for j in range(COLUMNAS):
            x = INICIO_X + j * TAM_CASILLA + TAM_CASILLA // 2
            y = INICIO_Y + i * TAM_CASILLA + TAM_CASILLA // 2

            if tablero[i][j] == "X":
                color = ROJO
            elif tablero[i][j] == "O":
                color = AMARILLO
            else:
                color = BLANCO

            pygame.draw.circle(pantalla, color, (x, y), 31)

    pygame.draw.rect(pantalla, VERDE, (250, 635, 200, 40), border_radius=8)
    texto_boton = fuente_pequena.render("REINICIAR", True, BLANCO)
    pantalla.blit(texto_boton, (ANCHO // 2 - texto_boton.get_width() // 2, 640))


def colocar_ficha(col):
    global jugador, ganador, empate

    if ganador != "." or empate:
        return

    f = FILAS - 1
    while f >= 0 and tablero[f][col] != ".":
        f = f - 1

    if f < 0:
        return

    tablero[f][col] = jugador

    direcciones = [(0, 1), (1, 0), (1, 1), (1, -1)]

    for df, dc in direcciones:
        cantidad = 1

        for sentido in [1, -1]:
            i = f + df * sentido
            j = col + dc * sentido

            while (0 <= i < FILAS and 0 <= j < COLUMNAS
                   and tablero[i][j] == jugador):
                cantidad += 1
                i += df * sentido
                j += dc * sentido

        if cantidad >= 4:
            ganador = jugador
            return

    lleno = True
    for i in range(FILAS):
        for j in range(COLUMNAS):
            if tablero[i][j] == ".":
                lleno = False

    if lleno:
        empate = True
    else:
        if jugador == "X":
            jugador = "O"
        else:
            jugador = "X"


def reiniciar():
    global tablero, jugador, ganador, empate

    tablero = []
    for i in range(FILAS):
        fila = []
        for j in range(COLUMNAS):
            fila.append(".")
        tablero.append(fila)

    jugador = "X"
    ganador = "."
    empate = False


reloj = pygame.time.Clock()
ejecutando = True

while ejecutando:
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            ejecutando = False

        if evento.type == pygame.MOUSEBUTTONDOWN:
            x, y = evento.pos

            if 250 <= x <= 450 and 635 <= y <= 675:
                reiniciar()

            elif (INICIO_X <= x < INICIO_X + COLUMNAS * TAM_CASILLA
                  and INICIO_Y <= y < INICIO_Y + FILAS * TAM_CASILLA):
                col = (x - INICIO_X) // TAM_CASILLA
                colocar_ficha(col)

    dibujar_tablero()
    pygame.display.update()
    reloj.tick(60)

pygame.quit()
sys.exit()
