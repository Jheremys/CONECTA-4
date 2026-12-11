"""
juego.py - EJECUTA ESTE ARCHIVO:   python juego.py

Une las otras dos partes:
    logica.py   -> las reglas del juego (tablero, ganador, deshacer, historial)
                   y la comunicacion con C++ (ranking)
    interfaz.py -> todo lo que se dibuja en pantalla

Ranking:  Python guarda historial.csv -> ejecuta el programa de C++ (subprocess) ->
          C++ genera ranking.csv -> Python lo lee y lo muestra en la ventana de ranking.

Carpeta python_juego: juego.py, interfaz.py, logica.py, los sprites (.png) y la fuente 04B_30__.TTF.
Carpeta cpp_datos:    main.cpp, nodo.h, ranking.cpp y el programa compilado.
Necesitas pygame 2:  pip install pygame
"""
import sys
import pygame

from logica import FILAS, crear_tablero, colocar_ficha, deshacer_jugada, actualizar_ranking
import interfaz

FPS = 60
VELOCIDAD_CAIDA = 8          # pixeles que baja la ficha en cada cuadro
MAX_NOMBRE = 12              # letras maximas del nombre
LETRAS_PERMITIDAS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 "   # las que tiene la fuente


def partida_nueva():
    """Devuelve los valores iniciales de una partida."""
    tablero = crear_tablero()
    jugador = "X"
    ganador = "."
    empate = False
    turnos_totales = 0
    resultado_registrado = False
    pila_movimientos = []
    return tablero, jugador, ganador, empate, turnos_totales, resultado_registrado, pila_movimientos


def fila_libre(tablero, columna):
    """Fila donde va a caer la ficha en esa columna (-1 si la columna esta llena)."""
    fila = FILAS - 1
    while fila >= 0 and tablero[fila][columna] != ".":
        fila = fila - 1
    return fila


def texto_del_titulo(jugador, ganador, empate, nombre1, nombre2):
    """Devuelve el texto de arriba del tablero y su color."""
    if ganador == "X":
        return "GANA " + nombre1 + "!", interfaz.DORADO
    if ganador == "O":
        return "GANA " + nombre2 + "!", interfaz.DORADO
    if empate:
        return "EMPATE!", interfaz.DORADO
    if jugador == "X":
        return "TURNO DE " + nombre1, interfaz.BLANCO
    return "TURNO DE " + nombre2, interfaz.BLANCO


def main():
    pygame.init()
    ventana, lienzo = interfaz.crear_ventana()
    recursos = interfaz.cargar_recursos()
    reloj = pygame.time.Clock()

    # --- en que pantalla estamos: "tutorial", "seleccion" o "juego" ---
    estado = "tutorial"

    # --- seleccion de jugadores ---
    jugador_eligiendo = 1        # 1 o 2
    nombre_escrito = ""
    color_elegido = 0            # 0=rojo, 1=verde, 2=naranja, 3=azul, 4=morado, 5=rosado
    color_bloqueado = -1         # color que ya eligio el jugador 1 (-1 = ninguno)
    nombre1 = "JUGADOR 1"
    color1 = 0
    nombre2 = "JUGADOR 2"
    color2 = 1

    # --- partida ---
    tablero, jugador, ganador, empate, turnos_totales, resultado_registrado, pila_movimientos = partida_nueva()

    # --- ventana del ranking (datos que genera C++) ---
    mostrar_ranking = False
    ranking = []                 # lista de (posicion, jugador, victorias, partidas, promedio)
    mensaje_ranking = ""         # texto cuando no hay datos que mostrar

    # --- ficha que esta cayendo ---
    cayendo = False
    ficha_x = 0
    ficha_y = 0
    ficha_y_final = 0
    ficha_columna = 0
    ficha_jugador = "X"

    while True:
        reloj.tick(FPS)

        # ============================================================
        #  EVENTOS (clics y teclas)
        # ============================================================
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            hizo_clic = evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1
            apreto_enter = evento.type == pygame.KEYDOWN and evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER)
            apreto_escape = evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE
            if hizo_clic:
                # la ventana es ESCALA veces mas grande que el lienzo, por eso se divide
                x = evento.pos[0] // interfaz.ESCALA
                y = evento.pos[1] // interfaz.ESCALA

            # ---------- VENTANA DE RANKING (mientras esta abierta, lo demas no responde) ----------
            if mostrar_ranking:
                if apreto_enter or apreto_escape or (hizo_clic and interfaz.dentro(x, y, interfaz.PLAY_RANKING)):
                    mostrar_ranking = False

            # ---------- TUTORIAL ----------
            elif estado == "tutorial":
                if apreto_enter or (hizo_clic and interfaz.dentro(x, y, interfaz.PLAY_TUTORIAL)):
                    estado = "seleccion"

            # ---------- SELECCION DE NOMBRE Y COLOR ----------
            elif estado == "seleccion":
                confirmar = apreto_enter

                if hizo_clic:
                    indice = interfaz.color_en(x, y)
                    # no se puede elegir el color que ya tiene el otro jugador
                    if indice != -1 and indice != color_bloqueado:
                        color_elegido = indice
                    if interfaz.dentro(x, y, interfaz.PLAY_SELECCION):
                        confirmar = True

                if evento.type == pygame.KEYDOWN and not apreto_enter:
                    if evento.key == pygame.K_BACKSPACE:
                        nombre_escrito = nombre_escrito[:-1]
                    else:
                        letra = evento.unicode.upper()
                        # solo letras que existan en la fuente (la fuente no tiene la enie ni tildes)
                        if len(letra) == 1 and letra in LETRAS_PERMITIDAS and len(nombre_escrito) < MAX_NOMBRE:
                            nombre_escrito = nombre_escrito + letra

                if confirmar:
                    nombre = nombre_escrito.strip()
                    if jugador_eligiendo == 1:
                        if nombre == "":
                            nombre = "JUGADOR 1"
                        nombre1 = nombre
                        color1 = color_elegido
                        # ahora le toca al jugador 2
                        jugador_eligiendo = 2
                        nombre_escrito = ""
                        color_bloqueado = color1
                        if color1 == 0:
                            color_elegido = 1
                        else:
                            color_elegido = 0
                    else:
                        if nombre == "":
                            nombre = "JUGADOR 2"
                        if nombre == nombre1:
                            nombre = nombre[:MAX_NOMBRE - 2] + " 2"    # no pueden llamarse igual
                        nombre2 = nombre
                        color2 = color_elegido
                        tablero, jugador, ganador, empate, turnos_totales, resultado_registrado, pila_movimientos = partida_nueva()
                        estado = "juego"

            # ---------- JUEGO ----------
            elif estado == "juego" and hizo_clic:
                terminada = ganador != "." or empate

                if interfaz.dentro(x, y, interfaz.BOTON_RANKING):
                    if not cayendo:
                        # Python -> C++ -> ranking.csv -> Python
                        ranking, mensaje_ranking = actualizar_ranking()
                        mostrar_ranking = True

                elif interfaz.dentro(x, y, interfaz.BOTON_REINICIAR):
                    tablero, jugador, ganador, empate, turnos_totales, resultado_registrado, pila_movimientos = partida_nueva()
                    cayendo = False

                elif interfaz.dentro(x, y, interfaz.BOTON_DESHACER):
                    # Si la partida ya termino NO se deshace: logica.py ya guardo el resultado
                    # en historial.csv y se guardaria una segunda fila de la misma partida.
                    if not cayendo and not terminada and len(pila_movimientos) > 0:
                        jugador, ganador, empate, turnos_totales, resultado_registrado = deshacer_jugada(
                            tablero, pila_movimientos, turnos_totales, jugador)

                elif not cayendo and not terminada:
                    columna = interfaz.columna_en(x, y)
                    if columna != -1:
                        fila = fila_libre(tablero, columna)
                        if fila != -1:      # si es -1 la columna esta llena y no pasa nada
                            cayendo = True
                            ficha_columna = columna
                            ficha_x, ficha_y_final = interfaz.pos_ficha(columna, fila)
                            ficha_y = interfaz.TABLERO_Y - interfaz.FICHA    # empieza arriba del tablero
                            ficha_jugador = jugador

        # ============================================================
        #  MOVER LA FICHA QUE CAE
        # ============================================================
        if cayendo:
            ficha_y = ficha_y + VELOCIDAD_CAIDA
            if ficha_y >= ficha_y_final:
                # la ficha llego: recien ahora se avisa a la logica
                cayendo = False
                ya_estaba_registrado = resultado_registrado
                jugador, ganador, empate, turnos_totales, resultado_registrado = colocar_ficha(
                    tablero, ficha_columna, jugador, ganador, empate, turnos_totales,
                    nombre1, nombre2, resultado_registrado, pila_movimientos)
                if resultado_registrado and not ya_estaba_registrado:
                    # la partida termino y logica.py ya guardo y cerro historial.csv:
                    # se llama a C++ para que actualice ranking.csv
                    ranking, mensaje_ranking = actualizar_ranking()

        # ============================================================
        #  DIBUJAR
        # ============================================================
        interfaz.dibujar_fondo(lienzo, recursos)
        interfaz.dibujar_fichas(lienzo, recursos, tablero, color1, color2)

        if cayendo:
            if ficha_jugador == "X":
                interfaz.dibujar_ficha_cayendo(lienzo, recursos, color1, ficha_x, ficha_y)
            else:
                interfaz.dibujar_ficha_cayendo(lienzo, recursos, color2, ficha_x, ficha_y)

        if estado == "juego":
            interfaz.dibujar_cajas(lienzo, recursos, nombre1, color1, nombre2, color2)
            texto, color = texto_del_titulo(jugador, ganador, empate, nombre1, nombre2)
            interfaz.dibujar_titulo(lienzo, recursos, texto, color)
            if mostrar_ranking:
                interfaz.dibujar_ranking(lienzo, recursos, ranking, mensaje_ranking)
        elif estado == "tutorial":
            interfaz.dibujar_tutorial(lienzo, recursos)
        else:
            interfaz.dibujar_seleccion(lienzo, recursos, jugador_eligiendo,
                                       nombre_escrito, color_elegido, color_bloqueado)

        interfaz.mostrar(ventana, lienzo)


if __name__ == "__main__":
    main()
