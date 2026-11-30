import sys
import pygame
from logica import (
    crear_tablero, inicializar_cola_turnos, obtener_turno_actual,
    alternar_turno, colocar_ficha, deshacer_jugada,
    verificar_victoria, verificar_empate, guardar_resultado_csv
)
from interfaz import inicializar_gui, dibujar_tablero, obtener_columna

def main():
    pantalla, fuente, fuente_peq = inicializar_gui()

    # Inicialización de estado y estructuras
    tablero = crear_tablero()
    cola_turnos = inicializar_cola_turnos()  # Cola (Queue)
    pila_movimientos = []                   # Pila (Stack)
    
    estado_juego = "JUGANDO"
    turnos_totales = 0
    registrado = False
    mensaje_extra = ""

    reloj = pygame.time.Clock()
    ejecutando = True

    while ejecutando:
        jugador_actual = obtener_turno_actual(cola_turnos)

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                ejecutando = False

            elif evento.type == pygame.MOUSEBUTTONDOWN:
                x, y = evento.pos

                # Botón REINICIAR (140 <= x <= 320, 640 <= y <= 685)
                if 140 <= x <= 320 and 640 <= y <= 685:
                    tablero = crear_tablero()
                    cola_turnos = inicializar_cola_turnos()
                    pila_movimientos.clear()
                    estado_juego = "JUGANDO"
                    turnos_totales = 0
                    registrado = False
                    mensaje_extra = ""

                # Botón DESHACER (380 <= x <= 560, 640 <= y <= 685)
                elif 380 <= x <= 560 and 640 <= y <= 685:
                    if estado_juego == "JUGANDO":
                        exito_undo = deshacer_jugada(tablero, pila_movimientos, cola_turnos)
                        if not exito_undo:
                            mensaje_extra = "¡La pila está vacía!"
                        else:
                            mensaje_extra = ""

                # Clic en el tablero de juego
                elif estado_juego == "JUGANDO":
                    col = obtener_columna(x)
                    if col != -1:
                        exito, fila = colocar_ficha(tablero, col, jugador_actual, pila_movimientos)
                        if exito:
                            turnos_totales += 1
                            mensaje_extra = ""
                            
                            # Verificar si hay 4 en línea
                            if verificar_victoria(tablero, fila, col, jugador_actual):
                                estado_juego = f"GANADOR_{jugador_actual}"
                            elif verificar_empate(tablero):
                                estado_juego = "EMPATE"
                            else:
                                alternar_turno(cola_turnos)

        # Registro automático al finalizar la partida
        if estado_juego != "JUGANDO" and not registrado:
            ganador_nombre = f"Jugador {jugador_actual}" if "GANADOR" in estado_juego else "Empate"
            guardar_resultado_csv("Jeremy", "Damian", ganador_nombre, turnos_totales)
            registrado = True

        dibujar_tablero(pantalla, fuente, fuente_peq, tablero, jugador_actual, estado_juego, mensaje_extra)
        pygame.display.update()
        reloj.tick(60)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()