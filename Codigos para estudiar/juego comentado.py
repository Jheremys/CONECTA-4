import sys
import pygame
from logica import crear_tablero, colocar_ficha, deshacer_jugada
from interfaz import (
    inicializar_gui,
    mostrar_ventana1_titulo,
    mostrar_ventana2_configuracion,
    sincronizar_fichas_sprite,
    dibujar_tablero,
    INICIO_X,
    INICIO_Y,
    COLUMNAS,
    TAM_CASILLA,
    FILAS,
)


def main():
    # 1. Inicializar Pygame, ventana, fuentes pixel y sprites base de la escena
    pygame.init()
    pantalla, fuente_titulo, fuente_texto, fuente_pequena, escena = inicializar_gui()
    reloj = pygame.time.Clock()

    # 2. Mostrar la pantalla de título (ventana1.png). Si el usuario cierra, se sale
    continuar = mostrar_ventana1_titulo(pantalla, escena["recursos"], fuente_titulo, fuente_pequena, reloj)
    if not continuar:
        pygame.quit()
        sys.exit()

    # 3. Mostrar la pantalla para ingresar nombres y elegir colores de ficha
    config = mostrar_ventana2_configuracion(pantalla, escena["recursos"], fuente_texto, fuente_pequena, reloj)
    if config is None:
        pygame.quit()
        sys.exit()

    # Desempaquetar los datos elegidos por ambos jugadores
    nombre_x, nombre_o, color_x, color_o = config

    # 4. Inicializar el estado de una nueva partida
    tablero = crear_tablero()       # Matriz de 6 filas x 7 columnas llena de '.'
    pila_movimientos = []           # Pila (LIFO) para guardar cada jugada y poder deshacerla
    jugador = "X"                   # Empieza el Jugador 1 ('X')
    ganador = "."                   # '.' significa que todavía no hay ganador
    empate = False                  # True cuando el tablero se llena sin 4 en línea
    resultado_registrado = False    # Evita registrar el resultado más de una vez al terminar
    turnos_totales = 0              # Contador de jugadas realizadas en la partida

    ejecutando = True

    # 5. Bucle principal del juego: revisa eventos, actualiza estado y redibuja
    while ejecutando:
        for evento in pygame.event.get():
            # Si el usuario pulsa la X de la ventana, termina el bucle
            if evento.type == pygame.QUIT:
                ejecutando = False

            # Detectar clic izquierdo del ratón (button == 1)
            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                x, y = evento.pos

                # Caso 1: Clic en el botón RESTART -> Reinicia todas las variables de la partida
                if escena["btn_restart"].fue_clicado((x, y)):
                    tablero = crear_tablero()
                    pila_movimientos.clear()
                    jugador = "X"
                    ganador = "."
                    empate = False
                    resultado_registrado = False
                    turnos_totales = 0
                    sincronizar_fichas_sprite(escena, tablero, color_x, color_o)

                # Caso 2: Clic en el botón DESHACER -> Revierte la última jugada usando la pila
                elif escena["btn_deshacer"].fue_clicado((x, y)):
                    jugador, ganador, empate, turnos_totales, resultado_registrado = deshacer_jugada(
                        tablero, pila_movimientos, turnos_totales, jugador
                    )
                    sincronizar_fichas_sprite(escena, tablero, color_x, color_o)

                # Caso 3: Clic dentro del área del tablero -> Calcula columna y coloca ficha
                elif (
                    INICIO_X <= x < INICIO_X + COLUMNAS * TAM_CASILLA
                    and INICIO_Y <= y < INICIO_Y + FILAS * TAM_CASILLA
                ):
                    # Convierte la coordenada X del clic en el índice de columna (0 a 6)
                    col = (x - INICIO_X) // TAM_CASILLA
                    jugador, ganador, empate, turnos_totales, resultado_registrado = colocar_ficha(
                        tablero,
                        col,
                        jugador,
                        ganador,
                        empate,
                        turnos_totales,
                        nombre_x,
                        nombre_o,
                        resultado_registrado,
                        pila_movimientos,
                    )
                    sincronizar_fichas_sprite(escena, tablero, color_x, color_o)

        # Redibujar el tablero, fichas, marcadores y botones en cada vuelta del bucle
        dibujar_tablero(
            pantalla,
            fuente_texto,
            fuente_pequena,
            tablero,
            jugador,
            ganador,
            empate,
            nombre_x,
            nombre_o,
            escena,
            color_x=color_x,
            color_o=color_o,
        )
        pygame.display.update()
        reloj.tick(60)  # Mantiene un ritmo estable de 60 FPS

    # 6. Liberar recursos de Pygame y cerrar el programa limpiamente
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
    