import sys
import pygame
from logica import crear_tablero, colocar_ficha, deshacer_jugada
from interfaz import pedir_nombre, inicializar_gui, dibujar_tablero, ANCHO, INICIO_X, INICIO_Y, COLUMNAS, TAM_CASILLA, FILAS

def main():
    pygame.init()
    nombre_x = pedir_nombre("Nombre del Jugador 1 (Rojo / X)", "Jugador 1")
    nombre_o = pedir_nombre("Nombre del Jugador 2 (Amarillo / O)", "Jugador 2")

    pantalla, fuente, fuente_mediana, fuente_pequena = inicializar_gui()

    tablero = crear_tablero()
    pila_movimientos = []
    jugador = "X"
    ganador = "."
    empate = False
    resultado_registrado = False
    turnos_totales = 0

    reloj = pygame.time.Clock()
    ejecutando = True

    while ejecutando:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                ejecutando = False

            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                x, y = evento.pos

                if 130 <= x <= 320 and 635 <= y <= 675:
                    tablero = crear_tablero()
                    pila_movimientos.clear()
                    jugador = "X"
                    ganador = "."
                    empate = False
                    resultado_registrado = False
                    turnos_totales = 0

                elif 360 <= x <= 550 and 635 <= y <= 675:
                    jugador, ganador, empate, turnos_totales, resultado_registrado = deshacer_jugada(
                        tablero, pila_movimientos, turnos_totales, jugador
                    )

                elif (INICIO_X <= x < INICIO_X + COLUMNAS * TAM_CASILLA
                      and INICIO_Y <= y < INICIO_Y + FILAS * TAM_CASILLA):
                    col = (x - INICIO_X) // TAM_CASILLA
                    jugador, ganador, empate, turnos_totales, resultado_registrado = colocar_ficha(
                        tablero, col, jugador, ganador, empate, turnos_totales, nombre_x, nombre_o, resultado_registrado, pila_movimientos
                    )

        dibujar_tablero(pantalla, fuente, fuente_mediana, fuente_pequena, tablero, jugador, ganador, empate, nombre_x, nombre_o)
        pygame.display.update()
        reloj.tick(60)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
