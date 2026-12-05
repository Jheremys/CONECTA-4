FILAS = 6
COLUMNAS = 7


def crear_tablero():
    """
    Crea y devuelve una matriz de 6 filas por 7 columnas llena de '.'.
    La fila 0 es la superior y la fila 5 (FILAS - 1) es la inferior (donde caen las fichas).
    """
    tablero = []
    for _ in range(FILAS):
        fila = []
        for _ in range(COLUMNAS):
            fila.append(".")
        tablero.append(fila)
    return tablero


def obtener_fila_libre(tablero, col):
    """
    Busca desde la fila más baja (FILAS - 1) hacia arriba (0) la primera casilla
    vacía ('.') en la columna 'col'.
    Devuelve el índice de esa fila o -1 si la columna está llena.
    """
    for fila in range(FILAS - 1, -1, -1):
        if tablero[fila][col] == ".":
            return fila
    return -1


def tablero_lleno(tablero):
    """
    Revisa si ya no queda ninguna casilla vacía ('.') en el tablero.
    Devuelve True si está completamente lleno y False si hay al menos un espacio libre.
    """
    for fila in range(FILAS):
        for col in range(COLUMNAS):
            if tablero[fila][col] == ".":
                return False
    return True


def hay_ganador(tablero, ficha):
    """
    Comprueba si 'ficha' ('X' u 'O') tiene 4 casillas consecutivas iguales en:
    1. Horizontal (misma fila, columnas contiguas).
    2. Vertical (misma columna, filas contiguas).
    3. Diagonal descendente (baja hacia la derecha: +1 fila, +1 col).
    4. Diagonal ascendente (sube hacia la derecha: -1 fila, +1 col).
    """
    # 1. Revisión horizontal
    for fila in range(FILAS):
        for col in range(COLUMNAS - 3):
            if (
                tablero[fila][col] == ficha
                and tablero[fila][col + 1] == ficha
                and tablero[fila][col + 2] == ficha
                and tablero[fila][col + 3] == ficha
            ):
                return True

    # 2. Revisión vertical
    for fila in range(FILAS - 3):
        for col in range(COLUMNAS):
            if (
                tablero[fila][col] == ficha
                and tablero[fila + 1][col] == ficha
                and tablero[fila + 2][col] == ficha
                and tablero[fila + 3][col] == ficha
            ):
                return True

    # 3. Revisión diagonal descendente (\)
    for fila in range(FILAS - 3):
        for col in range(COLUMNAS - 3):
            if (
                tablero[fila][col] == ficha
                and tablero[fila + 1][col + 1] == ficha
                and tablero[fila + 2][col + 2] == ficha
                and tablero[fila + 3][col + 3] == ficha
            ):
                return True

    # 4. Revisión diagonal ascendente (/)
    for fila in range(3, FILAS):
        for col in range(COLUMNAS - 3):
            if (
                tablero[fila][col] == ficha
                and tablero[fila - 1][col + 1] == ficha
                and tablero[fila - 2][col + 2] == ficha
                and tablero[fila - 3][col + 3] == ficha
            ):
                return True

    return False


def colocar_ficha(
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
):
    """
    Intenta colocar la ficha del 'jugador' actual en la columna 'col'.
    - Si ya hay ganador o empate, o la columna es inválida/está llena, no modifica el tablero.
    - Guarda el movimiento en 'pila_movimientos' para permitir deshacer después.
    - Evalúa victoria o empate y alterna el turno si la partida continúa.
    """
    if ganador != "." or empate:
        return jugador, ganador, empate, turnos_totales, resultado_registrado

    if col < 0 or col >= COLUMNAS:
        return jugador, ganador, empate, turnos_totales, resultado_registrado

    fila = obtener_fila_libre(tablero, col)
    if fila == -1:
        return jugador, ganador, empate, turnos_totales, resultado_registrado

    # Coloca la ficha y registra el movimiento en la pila (LIFO)
    tablero[fila][col] = jugador
    turnos_totales += 1
    pila_movimientos.append((fila, col, jugador))

    # Verifica si este movimiento provocó victoria o empate
    if hay_ganador(tablero, jugador):
        ganador = jugador
        resultado_registrado = True
    elif tablero_lleno(tablero):
        empate = True
        resultado_registrado = True
    else:
        # Cambia el turno al otro jugador
        jugador = "O" if jugador == "X" else "X"

    return jugador, ganador, empate, turnos_totales, resultado_registrado


def deshacer_jugada(tablero, pila_movimientos, turnos_totales, jugador_actual):
    """
    Deshace el último movimiento guardado en 'pila_movimientos' (estructura LIFO:
    último en entrar, primero en salir).
    - Vacía la casilla en el tablero (vuelve a '.').
    - Devuelve el turno al jugador que hizo ese movimiento.
    - Reinicia los estados de ganador/empate para seguir jugando desde ese punto.
    """
    if len(pila_movimientos) == 0:
        return jugador_actual, ".", False, turnos_totales, False

    fila, col, ficha_anterior = pila_movimientos.pop()
    tablero[fila][col] = "."
    if turnos_totales > 0:
        turnos_totales -= 1

    return ficha_anterior, ".", False, turnos_totales, False
