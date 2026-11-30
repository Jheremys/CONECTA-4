import pygame

ANCHO = 700
ALTO = 720
FILAS = 6
COLUMNAS = 7
TAM_CASILLA = 80
INICIO_X = 70
INICIO_Y = 130

# Colores (RGB)
BLANCO = (255, 255, 255)
AZUL = (30, 90, 180)
ROJO = (230, 50, 50)
AMARILLO = (250, 210, 40)
NEGRO = (20, 20, 20)
VERDE = (40, 150, 80)
NARANJA = (230, 120, 30)

def inicializar_gui():
    pygame.init()
    pantalla = pygame.display.set_mode((ANCHO, ALTO))
    pygame.display.set_caption("Conecta 4 - Proyecto Integrador")
    fuente = pygame.font.SysFont(None, 42)
    fuente_peq = pygame.font.SysFont(None, 28)
    return pantalla, fuente, fuente_peq

def dibujar_tablero(pantalla, fuente, fuente_peq, tablero, jugador_actual, estado_juego, mensaje_extra=""):
    pantalla.fill(BLANCO)

    # Título principal
    titulo = fuente.render("4 EN RAYA", True, NEGRO)
    pantalla.blit(titulo, (ANCHO // 2 - titulo.get_width() // 2, 20))

    # Definición del mensaje superior
    if estado_juego == "JUGANDO":
        txt_estado = f"Turno: Jugador {jugador_actual}"
        color_txt = ROJO if jugador_actual == 1 else (180, 140, 0)
    elif estado_juego == "GANADOR_1":
        txt_estado = "¡Gana el Jugador 1 (Rojo)!"
        color_txt = ROJO
    elif estado_juego == "GANADOR_2":
        txt_estado = "¡Gana el Jugador 2 (Amarillo)!"
        color_txt = (180, 140, 0)
    elif estado_juego == "EMPATE":
        txt_estado = "¡Tablero Lleno - Empate!"
        color_txt = NEGRO

    if mensaje_extra:
        txt_estado = mensaje_extra

    texto = fuente_peq.render(txt_estado, True, color_txt)
    pantalla.blit(texto, (ANCHO // 2 - texto.get_width() // 2, 75))

    # Base Azul del Tablero
    pygame.draw.rect(
        pantalla, AZUL,
        (INICIO_X, INICIO_Y, COLUMNAS * TAM_CASILLA, FILAS * TAM_CASILLA),
        border_radius=10
    )

    # Rejilla y Fichas (0: Blanca, 1: Roja, 2: Amarilla)
    for i in range(FILAS):
        for j in range(COLUMNAS):
            x = INICIO_X + j * TAM_CASILLA + TAM_CASILLA // 2
            y = INICIO_Y + i * TAM_CASILLA + TAM_CASILLA // 2

            if tablero[i][j] == 1:
                color = ROJO
            elif tablero[i][j] == 2:
                color = AMARILLO
            else:
                color = BLANCO

            pygame.draw.circle(pantalla, color, (x, y), 31)

    # Botón 1: REINICIAR (Izquierda)
    pygame.draw.rect(pantalla, VERDE, (140, 640, 180, 45), border_radius=8)
    txt_btn1 = fuente_peq.render("REINICIAR", True, BLANCO)
    pantalla.blit(txt_btn1, (140 + 90 - txt_btn1.get_width() // 2, 652))

    # Botón 2: DESHACER (Derecha - Pila)
    pygame.draw.rect(pantalla, NARANJA, (380, 640, 180, 45), border_radius=8)
    txt_btn2 = fuente_peq.render("DESHACER (Pila)", True, BLANCO)
    pantalla.blit(txt_btn2, (380 + 90 - txt_btn2.get_width() // 2, 652))

def obtener_columna(pos_x):
    if INICIO_X <= pos_x < INICIO_X + COLUMNAS * TAM_CASILLA:
        return (pos_x - INICIO_X) // TAM_CASILLA
    return -1