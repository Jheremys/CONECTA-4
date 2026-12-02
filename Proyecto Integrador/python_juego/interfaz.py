import pygame

ANCHO = 680
ALTO = 700

BLANCO = (255, 255, 255)
AZUL = (30, 90, 180)
ROJO = (230, 50, 50)
AMARILLO = (250, 210, 40)
NEGRO = (20, 20, 20)
VERDE = (40, 150, 80)
NARANJA = (230, 120, 30)

FILAS = 6
COLUMNAS = 7
TAM_CASILLA = 80
INICIO_X = 60
INICIO_Y = 130

def pedir_nombre(etiqueta, por_defecto):
    nombre = input(f"{etiqueta} (por defecto '{por_defecto}'): ").strip()
    return nombre if nombre else por_defecto

def inicializar_gui():
    pantalla = pygame.display.set_mode((ANCHO, ALTO))
    pygame.display.set_caption("4 EN RAYA")
    fuente = pygame.font.SysFont(None, 42)
    fuente_mediana = pygame.font.SysFont(None, 32)
    fuente_pequena = pygame.font.SysFont(None, 26)
    return pantalla, fuente, fuente_mediana, fuente_pequena

def dibujar_tablero(pantalla, fuente, fuente_mediana, fuente_pequena, tablero, jugador, ganador, empate, nombre_x, nombre_o):
    pantalla.fill(BLANCO)

    titulo = fuente.render("4 EN RAYA", True, NEGRO)
    pantalla.blit(titulo, (ANCHO // 2 - titulo.get_width() // 2, 25))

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
    pantalla.blit(texto, (ANCHO // 2 - texto.get_width() // 2, 85))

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

    pygame.draw.rect(pantalla, VERDE, (130, 635, 190, 40), border_radius=8)
    texto_btn1 = fuente_pequena.render("NUEVA PARTIDA", True, BLANCO)
    pantalla.blit(texto_btn1, (130 + 95 - texto_btn1.get_width() // 2, 645))

    pygame.draw.rect(pantalla, NARANJA, (360, 635, 190, 40), border_radius=8)
    texto_btn2 = fuente_pequena.render("DESHACER", True, BLANCO)
    pantalla.blit(texto_btn2, (360 + 95 - texto_btn2.get_width() // 2, 645))
