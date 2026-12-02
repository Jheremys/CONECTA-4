import pygame
import sys

pygame.init()

ANCHO = 960
ALTO = 700
pantalla = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("4 EN RAYA - MODO RANKING")

BLANCO = (255, 255, 255)
AZUL = (30, 90, 180)
ROJO = (230, 50, 50)
AMARILLO = (250, 210, 40)
NEGRO = (20, 20, 20)
GRIS = (180, 180, 180)
GRIS_CLARO = (242, 245, 248)
VERDE = (40, 150, 80)
NARANJA = (220, 120, 30)

fuente = pygame.font.SysFont(None, 42)
fuente_mediana = pygame.font.SysFont(None, 32)
fuente_pequena = pygame.font.SysFont(None, 26)

FILAS = 6
COLUMNAS = 7
TAM_CASILLA = 80
INICIO_X = 60
INICIO_Y = 130


def pedir_nombre(etiqueta, por_defecto):
    nombre = input(f"{etiqueta} (por defecto '{por_defecto}'): ").strip()
    return nombre if nombre else por_defecto


nombre_x = pedir_nombre("Nombre del Jugador 1 (Rojo / X)", "Jugador 1")
nombre_o = pedir_nombre("Nombre del Jugador 2 (Amarillo / O)", "Jugador 2")

# Diccionario de ranking: {nombre: {"ganadas": int, "empates": int, "partidas": int}}
ranking = {
    nombre_x: {"ganadas": 0, "empates": 0, "partidas": 0},
    nombre_o: {"ganadas": 0, "empates": 0, "partidas": 0},
}

tablero = []
for i in range(FILAS):
    fila = []
    for j in range(COLUMNAS):
        fila.append(".")
    tablero.append(fila)

jugador = "X"
ganador = "."
empate = False
resultado_registrado = False


def registrar_resultado():
    global resultado_registrado
    if resultado_registrado:
        return

    ranking[nombre_x]["partidas"] += 1
    ranking[nombre_o]["partidas"] += 1

    if ganador == "X":
        ranking[nombre_x]["ganadas"] += 1
    elif ganador == "O":
        ranking[nombre_o]["ganadas"] += 1
    elif empate:
        ranking[nombre_x]["empates"] += 1
        ranking[nombre_o]["empates"] += 1

    resultado_registrado = True


def obtener_ranking_ordenado():
    return sorted(
        ranking.items(),
        key=lambda item: (item[1]["ganadas"], item[1]["empates"], -item[1]["partidas"]),
        reverse=True,
    )


def dibujar_ranking():
    panel_x = 640
    panel_y = 130
    panel_ancho = 290
    panel_alto = 480

    pygame.draw.rect(
        pantalla, GRIS_CLARO, (panel_x, panel_y, panel_ancho, panel_alto), border_radius=12
    )
    pygame.draw.rect(
        pantalla, GRIS, (panel_x, panel_y, panel_ancho, panel_alto), width=2, border_radius=12
    )

    titulo_rk = fuente_mediana.render("RANKING", True, NEGRO)
    pantalla.blit(titulo_rk, (panel_x + panel_ancho // 2 - titulo_rk.get_width() // 2, panel_y + 18))

    encabezado = fuente_pequena.render("Jugador          V    E    PJ", True, (90, 90, 90))
    pantalla.blit(encabezado, (panel_x + 18, panel_y + 62))
    pygame.draw.line(
        pantalla, GRIS, (panel_x + 15, panel_y + 88), (panel_x + panel_ancho - 15, panel_y + 88), 1
    )

    ordenado = obtener_ranking_ordenado()
    y_actual = panel_y + 105

    for idx, (jug, stats) in enumerate(ordenado, start=1):
        color_fila = NEGRO if idx > 1 else VERDE
        nombre_corto = jug[:12]

        texto_nombre = fuente_pequena.render(f"{idx}. {nombre_corto}", True, color_fila)
        texto_v = fuente_pequena.render(str(stats["ganadas"]), True, color_fila)
        texto_e = fuente_pequena.render(str(stats["empates"]), True, color_fila)
        texto_pj = fuente_pequena.render(str(stats["partidas"]), True, color_fila)

        pantalla.blit(texto_nombre, (panel_x + 18, y_actual))
        pantalla.blit(texto_v, (panel_x + 172, y_actual))
        pantalla.blit(texto_e, (panel_x + 212, y_actual))
        pantalla.blit(texto_pj, (panel_x + 250, y_actual))

        y_actual += 42

    pygame.draw.rect(pantalla, NARANJA, (panel_x + 35, panel_y + 415, 220, 38), border_radius=8)
    texto_limpiar = fuente_pequena.render("LIMPIAR RANKING", True, BLANCO)
    pantalla.blit(
        texto_limpiar,
        (panel_x + panel_ancho // 2 - texto_limpiar.get_width() // 2, panel_y + 424),
    )


def dibujar_tablero():
    pantalla.fill(BLANCO)

    titulo = fuente.render("4 EN RAYA", True, NEGRO)
    pantalla.blit(titulo, (340 - titulo.get_width() // 2, 25))

    if ganador == "X":
        mensaje = f"¡Gana {nombre_x}!"
        color_mensaje = ROJO
    elif ganador == "O":
        mensaje = f"¡Gana {nombre_o}!"
        color_mensaje = (180, 140, 0)
    elif empate:
        mensaje = "¡Empate!"
        color_mensaje = NEGRO
    elif jugador == "X":
        mensaje = f"Turno: {nombre_x} (X)"
        color_mensaje = ROJO
    else:
        mensaje = f"Turno: {nombre_o} (O)"
        color_mensaje = (180, 140, 0)

    texto = fuente_mediana.render(mensaje, True, color_mensaje)
    pantalla.blit(texto, (340 - texto.get_width() // 2, 85))

    pygame.draw.rect(
        pantalla, AZUL,
        (INICIO_X, INICIO_Y, COLUMNAS * TAM_CASILLA, FILAS * TAM_CASILLA),
        border_radius=6,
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

    dibujar_ranking()

    pygame.draw.rect(pantalla, VERDE, (240, 635, 200, 40), border_radius=8)
    texto_boton = fuente_pequena.render("NUEVA PARTIDA", True, BLANCO)
    pantalla.blit(texto_boton, (340 - texto_boton.get_width() // 2, 645))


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
            registrar_resultado()
            return

    lleno = True
    for i in range(FILAS):
        for j in range(COLUMNAS):
            if tablero[i][j] == ".":
                lleno = False

    if lleno:
        empate = True
        registrar_resultado()
    else:
        jugador = "O" if jugador == "X" else "X"


def reiniciar():
    global tablero, jugador, ganador, empate, resultado_registrado

    tablero = []
    for i in range(FILAS):
        fila = []
        for j in range(COLUMNAS):
            fila.append(".")
        tablero.append(fila)

    jugador = "X"
    ganador = "."
    empate = False
    resultado_registrado = False


def limpiar_ranking():
    for jug in ranking:
        ranking[jug] = {"ganadas": 0, "empates": 0, "partidas": 0}


reloj = pygame.time.Clock()
ejecutando = True

while ejecutando:
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            ejecutando = False

        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            x, y = evento.pos

            # Botón NUEVA PARTIDA
            if 240 <= x <= 440 and 635 <= y <= 675:
                reiniciar()

            # Botón LIMPIAR RANKING
            elif 675 <= x <= 895 and 545 <= y <= 583:
                limpiar_ranking()

            # Clic en el tablero
            elif (INICIO_X <= x < INICIO_X + COLUMNAS * TAM_CASILLA
                  and INICIO_Y <= y < INICIO_Y + FILAS * TAM_CASILLA):
                col = (x - INICIO_X) // TAM_CASILLA
                colocar_ficha(col)

    dibujar_tablero()
    pygame.display.update()
    reloj.tick(60)

pygame.quit()
sys.exit()
