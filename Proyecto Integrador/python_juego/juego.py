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
    pygame.init()
    pantalla, fuente_titulo, fuente_texto, fuente_pequena, escena = inicializar_gui()
    reloj = pygame.time.Clock()

    continuar = mostrar_ventana1_titulo(pantalla, escena["recursos"], fuente_titulo, fuente_pequena, reloj)
    if not continuar:
        pygame.quit()
        sys.exit()

    config = mostrar_ventana2_configuracion(pantalla, escena["recursos"], fuente_texto, fuente_pequena, reloj)
    if config is None:
        pygame.quit()
        sys.exit()

    nombre_x, nombre_o, color_x, color_o = config

    tablero = crear_tablero()
    pila_movimientos = []
    jugador = "X"
    ganador = "."
    empate = False
    resultado_registrado = False
    turnos_totales = 0

    ejecutando = True

    while ejecutando:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                ejecutando = False

            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                x, y = evento.pos

                if escena["btn_restart"].fue_clicado((x, y)):
                    tablero = crear_tablero()
                    pila_movimientos.clear()
                    jugador = "X"
                    ganador = "."
                    empate = False
                    resultado_registrado = False
                    turnos_totales = 0
                    sincronizar_fichas_sprite(escena, tablero, color_x, color_o)

                elif escena["btn_deshacer"].fue_clicado((x, y)):
                    jugador, ganador, empate, turnos_totales, resultado_registrado = deshacer_jugada(
                        tablero, pila_movimientos, turnos_totales, jugador
                    )
                    sincronizar_fichas_sprite(escena, tablero, color_x, color_o)

                elif (
                    INICIO_X <= x < INICIO_X + COLUMNAS * TAM_CASILLA
                    and INICIO_Y <= y < INICIO_Y + FILAS * TAM_CASILLA
                ):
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
        reloj.tick(60)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
