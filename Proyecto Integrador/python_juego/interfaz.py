"""
interfaz.py - Todo lo que se dibuja en pantalla (pygame).

Son solo funciones: reciben lo que hay que dibujar y lo dibujan.
No decide las reglas (eso es logica.py) ni el flujo del juego (eso es juego.py).
"""
import os
import pygame

from logica import FILAS, COLUMNAS

# ---------------------------------------------------------------
# TAMANO DE LA VENTANA
# Tus sprites son de 640x360. Todo se dibuja en ese tamano y al final
# se agranda ESCALA veces para que se vea grande y con pixeles nitidos.
# ---------------------------------------------------------------
ANCHO = 640
ALTO = 360
ESCALA = 2        # 2 -> ventana de 1280x720.   3 -> 1920x1080 (solo si tu pantalla es mas grande)

CARPETA = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------
# COLORES
# ---------------------------------------------------------------
BLANCO = (255, 255, 255)
SOMBRA = (57, 33, 49)
DORADO = (255, 209, 64)

# ---------------------------------------------------------------
# POSICIONES (en pixeles del sprite de 640x360)
# Un rectangulo se guarda como (x, y, ancho, alto)
# ---------------------------------------------------------------
TABLERO_X = 186
TABLERO_Y = 64
TABLERO_ANCHO = 268
TABLERO_ALTO = 231
FICHA = 32        # tamano de una ficha
PASO = 37         # distancia entre fichas: 32 de ficha + 5 de separacion
MARGEN = 7        # borde del tablero hasta la primera ficha

BOTON_DESHACER = (205, 302, 81, 56)
BOTON_REINICIAR = (307, 302, 129, 56)
PLAY_TUTORIAL = (257, 264, 132, 54)      # boton play de ventana1.png
PLAY_SELECCION = (255, 247, 132, 54)     # boton play de ventana2.png
BOTON_RANKING = (549, 320, 88, 37)       # boton RANKING (esquina inferior derecha)
PLAY_RANKING = (259, 269, 132, 54)       # boton play de ventana_ranking.png (cierra la ventana)

# Esquina de cada circulo de color de ventana2.png
# Orden: ROJO, VERDE, NARANJA, AZUL, MORADO, ROSADO
CIRCULOS = [(215, 201), (252, 201), (290, 201), (327, 201), (364, 201), (400, 201)]

CAJA1 = (14, 21, 157, 65)      # caja del jugador 1 (izquierda)
CAJA2 = (469, 20, 157, 65)     # caja del jugador 2 (derecha)


# ---------------------------------------------------------------
# CREAR LA VENTANA Y CARGAR SPRITES
# ---------------------------------------------------------------
def crear_ventana():
    pygame.display.set_caption("Conecta 4")
    ventana = pygame.display.set_mode((ANCHO * ESCALA, ALTO * ESCALA))   # ventana normal
    lienzo = pygame.Surface((ANCHO, ALTO))     # aqui se dibuja todo (tamano 640x360)
    return ventana, lienzo


def cargar_imagen(nombre):
    ruta = os.path.join(CARPETA, nombre)
    return pygame.image.load(ruta).convert_alpha()


def cargar_recursos():
    """Carga todos los sprites y la fuente en un diccionario."""
    recursos = {}
    recursos["fondo"] = cargar_imagen("fondoxd.png")
    recursos["tablero"] = cargar_imagen("tablero.png")
    recursos["botones"] = cargar_imagen("botones.png")
    recursos["ventana1"] = cargar_imagen("ventana1.png")
    recursos["ventana2"] = cargar_imagen("ventana2.png")
    # boton_ranking.png es del tamano de toda la pantalla; se recorta solo la zona del boton
    # (asi no se dibuja ningun pixel suelto que haya quedado en el resto de la imagen)
    imagen_boton = cargar_imagen("boton_ranking.png")
    recursos["boton_ranking"] = imagen_boton.subsurface(BOTON_RANKING)
    recursos["ventana_ranking"] = cargar_imagen("ventana_ranking.png")

    # El orden de esta lista es el mismo que el de CIRCULOS
    recursos["fichas"] = []
    for nombre in ["ROJO.png", "VERDE.png", "NARANJA.png", "AZUL.png", "MORADO.png", "ROSADO.png"]:
        recursos["fichas"].append(cargar_imagen(nombre))

    ruta_fuente = os.path.join(CARPETA, "04B_30__.TTF")
    recursos["fuente8"] = pygame.font.Font(ruta_fuente, 8)
    recursos["fuente16"] = pygame.font.Font(ruta_fuente, 16)

    # capa oscura transparente para detras de las ventanas
    velo = pygame.Surface((ANCHO, ALTO))
    velo.set_alpha(110)
    velo.fill((15, 4, 10))
    recursos["velo"] = velo
    return recursos


# ---------------------------------------------------------------
# CLICS: saber donde se hizo clic
# ---------------------------------------------------------------
def dentro(x, y, rectangulo):
    """True si el punto (x, y) esta dentro del rectangulo (x, y, ancho, alto)."""
    rx, ry, ancho, alto = rectangulo
    return rx <= x < rx + ancho and ry <= y < ry + alto


def color_en(x, y):
    """Devuelve el numero (0 a 5) del circulo de color donde se hizo clic, o -1."""
    for i in range(len(CIRCULOS)):
        cx, cy = CIRCULOS[i]
        if dentro(x, y, (cx, cy, FICHA, FICHA)):
            return i
    return -1


def columna_en(x, y):
    """Devuelve la columna (0 a 6) del tablero donde se hizo clic, o -1."""
    if x < TABLERO_X or x >= TABLERO_X + TABLERO_ANCHO:
        return -1
    if y >= TABLERO_Y + TABLERO_ALTO:
        return -1
    columna = (x - TABLERO_X - MARGEN + 2) // PASO
    if columna < 0 or columna >= COLUMNAS:
        return -1
    return columna


def pos_ficha(columna, fila):
    """Esquina (x, y) donde se dibuja la ficha de esa columna y fila."""
    x = TABLERO_X + MARGEN + columna * PASO
    y = TABLERO_Y + MARGEN + fila * PASO
    return x, y


# ---------------------------------------------------------------
# TEXTO
# ---------------------------------------------------------------
def elegir_fuente(recursos, texto, maximo):
    """Letra grande si el texto es corto, letra chica si es largo."""
    if len(texto) <= maximo:
        return recursos["fuente16"]
    return recursos["fuente8"]


def escribir(lienzo, fuente, texto, x, y_centro, color):
    """Escribe el texto empezando en x, centrado verticalmente en y_centro."""
    imagen = fuente.render(texto, False, color)
    lienzo.blit(imagen, (x, y_centro - imagen.get_height() // 2))


def escribir_centrado(lienzo, fuente, texto, x_centro, y_centro, color, sombra=None):
    imagen = fuente.render(texto, False, color)
    x = x_centro - imagen.get_width() // 2
    y = y_centro - imagen.get_height() // 2
    if sombra is not None:
        imagen_sombra = fuente.render(texto, False, sombra)
        lienzo.blit(imagen_sombra, (x + 1, y + 1))
    lienzo.blit(imagen, (x, y))


# ---------------------------------------------------------------
# DIBUJAR
# ---------------------------------------------------------------
def dibujar_fondo(lienzo, recursos):
    """Fondo (cielo, cajas y mesa) + tablero + botones (deshacer, reiniciar y ranking)."""
    lienzo.blit(recursos["fondo"], (0, 0))
    lienzo.blit(recursos["tablero"], (TABLERO_X, TABLERO_Y))
    lienzo.blit(recursos["botones"], (0, 0))
    lienzo.blit(recursos["boton_ranking"], (BOTON_RANKING[0], BOTON_RANKING[1]))


def dibujar_fichas(lienzo, recursos, tablero, color1, color2):
    """Dibuja las fichas que ya estan en el tablero. 'X' usa color1 y 'O' usa color2."""
    for fila in range(FILAS):
        for columna in range(COLUMNAS):
            celda = tablero[fila][columna]
            if celda == "X":
                lienzo.blit(recursos["fichas"][color1], pos_ficha(columna, fila))
            elif celda == "O":
                lienzo.blit(recursos["fichas"][color2], pos_ficha(columna, fila))


def dibujar_ficha_cayendo(lienzo, recursos, color, x, y):
    lienzo.blit(recursos["fichas"][color], (x, int(y)))


def dibujar_caja(lienzo, recursos, caja, nombre, color):
    """Ficha a la izquierda y nombre a la derecha, dentro de la caja."""
    x, y, ancho, alto = caja
    lienzo.blit(recursos["fichas"][color], (x + 8, y + alto // 2 - FICHA // 2))
    fuente = elegir_fuente(recursos, nombre, 6)
    escribir(lienzo, fuente, nombre, x + 8 + FICHA + 8, y + alto // 2, BLANCO)


def dibujar_cajas(lienzo, recursos, nombre1, color1, nombre2, color2):
    dibujar_caja(lienzo, recursos, CAJA1, nombre1, color1)
    dibujar_caja(lienzo, recursos, CAJA2, nombre2, color2)


def dibujar_titulo(lienzo, recursos, texto, color):
    """Texto de arriba del tablero ("TURNO DE ...", "GANA ...")."""
    fuente = elegir_fuente(recursos, texto, 15)
    escribir_centrado(lienzo, fuente, texto, ANCHO // 2, 22, color, SOMBRA)


def dibujar_tutorial(lienzo, recursos):
    lienzo.blit(recursos["velo"], (0, 0))
    lienzo.blit(recursos["ventana1"], (0, 0))


def dibujar_seleccion(lienzo, recursos, numero, nombre, color_elegido, color_bloqueado):
    """Ventana 2: nombre, colores y la flecha. numero = 1 o 2 (que jugador elige)."""
    lienzo.blit(recursos["velo"], (0, 0))
    lienzo.blit(recursos["ventana2"], (0, 0))

    escribir_centrado(lienzo, recursos["fuente16"], "JUGADOR " + str(numero), ANCHO // 2, 17, BLANCO, SOMBRA)

    # el color que ya tomo el jugador 1 se tapa con un circulo oscuro
    if color_bloqueado != -1:
        cx, cy = CIRCULOS[color_bloqueado]
        pygame.draw.circle(lienzo, (40, 20, 30), (cx + 16, cy + 16), 17)

    # nombre dentro de la caja de texto
    escribir(lienzo, recursos["fuente16"], nombre, 201, 158, BLANCO)

    # flecha (triangulo) arriba de la ficha elegida
    cx, cy = CIRCULOS[color_elegido]
    flecha = [(cx + 10, cy - 9), (cx + 22, cy - 9), (cx + 16, cy - 2)]
    pygame.draw.polygon(lienzo, BLANCO, flecha)


def dibujar_ranking(lienzo, recursos, ranking, mensaje):
    """Ventana del ranking con los 5 mejores jugadores (datos que genero C++ en ranking.csv).
    ranking = lista de (posicion, jugador, victorias, partidas, promedio_turnos)
    Si la lista esta vacia se muestra 'mensaje' (no hay partidas, error de C++, etc.)."""
    lienzo.blit(recursos["velo"], (0, 0))
    lienzo.blit(recursos["ventana_ranking"], (0, 0))
    escribir_centrado(lienzo, recursos["fuente16"], "RANKING", ANCHO // 2, 58, DORADO, SOMBRA)

    # sin datos: se escribe el mensaje (puede tener varias lineas separadas por \n)
    if len(ranking) == 0:
        y = 140
        for linea in mensaje.split("\n"):
            escribir_centrado(lienzo, recursos["fuente8"], linea, ANCHO // 2, y, BLANCO)
            y = y + 16
        return

    gris = (214, 160, 150)
    escribir_centrado(lienzo, recursos["fuente8"], "LOS 5 MEJORES JUGADORES", ANCHO // 2, 80, gris)

    # encabezados de las columnas
    escribir(lienzo, recursos["fuente8"], "JUGADOR", 118, 102, gris)
    escribir(lienzo, recursos["fuente8"], "VICT.", 330, 102, gris)
    escribir(lienzo, recursos["fuente8"], "PART.", 410, 102, gris)
    escribir(lienzo, recursos["fuente8"], "PROM.", 490, 102, gris)

    # una fila por jugador (maximo 5). El primer lugar va en dorado.
    for i in range(min(5, len(ranking))):
        posicion, nombre, victorias, partidas, promedio = ranking[i]
        y = 128 + i * 28
        if i == 0:
            color = DORADO
        else:
            color = BLANCO
        fuente = recursos["fuente16"]
        escribir(lienzo, fuente, str(posicion) + ".", 76, y, color)
        escribir(lienzo, fuente, nombre[:12].upper(), 118, y, color)
        escribir(lienzo, fuente, str(victorias), 330, y, color)
        escribir(lienzo, fuente, str(partidas), 410, y, color)
        escribir(lienzo, fuente, format(promedio, ".1f"), 490, y, color)


def mostrar(ventana, lienzo):
    """Agranda el lienzo de 640x360 al tamano de la ventana y lo muestra."""
    grande = pygame.transform.scale(lienzo, (ANCHO * ESCALA, ALTO * ESCALA))
    ventana.blit(grande, (0, 0))
    pygame.display.flip()
