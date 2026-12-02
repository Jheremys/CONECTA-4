import csv
import os
from datetime import datetime

FILAS = 6
COLUMNAS = 7

def crear_tablero():
    """Inicializa la matriz de 6x7 llena de ceros (0: Vacío, 1: Jugador 1, 2: Jugador 2)"""
    return [[0 for _ in range(COLUMNAS)] for _ in range(FILAS)]

def inicializar_cola_turnos():
    """Cola (FIFO): Define el orden inicial de los jugadores [1, 2]"""
    return [1, 2]

def obtener_turno_actual(cola_turnos):
    return cola_turnos[0]

def alternar_turno(cola_turnos):
    """Rota la cola desencolando el actual y re-encolándolo al final"""
    actual = cola_turnos.pop(0)
    cola_turnos.append(actual)

def colocar_ficha(tablero, col, jugador, pila_movimientos):
    """
    Calcula la gravedad en la columna elegida.
    Si se inserta con éxito, apila (Stack - LIFO) el movimiento (fila, columna, jugador).
    """
    if col < 0 or col >= COLUMNAS:
        return False, -1
    
    f = FILAS - 1
    while f >= 0 and tablero[f][col] != 0:
        f -= 1

    if f >= 0:
        tablero[f][col] = jugador
        pila_movimientos.append((f, col, jugador))  # Apilar jugada
        return True, f
    
    return False, -1  # Columna llena

def deshacer_jugada(tablero, pila_movimientos, cola_turnos):
    """
    Desapila (Pop) el último movimiento, limpia la casilla en la matriz
    y retrocede el turno en la cola.
    """
    if not pila_movimientos:
        return False
    
    fila, col, jugador_anterior = pila_movimientos.pop()
    tablero[fila][col] = 0
    
    # Retroceder el turno en la cola colocándolo al frente
    if cola_turnos[0] != jugador_anterior:
        cola_turnos.reverse()
    
    return True

def verificar_victoria(tablero, fila, col, jugador):
    """
    Modelo matemático: Verificación vectorial en 4 direcciones 
    (Horizontal, Vertical, Diagonal Principal, Diagonal Secundaria)
    """
    direcciones = [
        (0, 1),   # Horizontal
        (1, 0),   # Vertical
        (1, 1),   # Diagonal descendente
        (1, -1)   # Diagonal ascendente
    ]

    for df, dc in direcciones:
        consecutivas = 1
        
        # Sentido positivo y negativo del vector director
        for sentido in [1, -1]:
            f, c = fila + df * sentido, col + dc * sentido
            while 0 <= f < FILAS and 0 <= c < COLUMNAS and tablero[f][c] == jugador:
                consecutivas += 1
                f += df * sentido
                c += dc * sentido
                
        if consecutivas >= 4:
            return True
            
    return False

def verificar_empate(tablero):
    """El tablero está lleno si la primera fila (i=0) no tiene ceros"""
    for j in range(COLUMNAS):
        if tablero[0][j] == 0:
            return False
    return True

def guardar_resultado_csv(jugador1, jugador2, ganador, turnos_totales, ruta="historial.csv"):
    """Anexa el resultado final al archivo compartido historial.csv"""
    id_partida = 1
    existe = os.path.exists(ruta)
    
    if existe:
        with open(ruta, mode="r", encoding="utf-8") as f:
            lineas = list(csv.reader(f))
            if len(lineas) > 1:
                try:
                    id_partida = int(lineas[-1][0]) + 1
                except ValueError:
                    id_partida = len(lineas)

    fecha_hoy = datetime.now().strftime("%Y-%m-%d")
    
    with open(ruta, mode="a", newline="", encoding="utf-8") as f:
        escritor = csv.writer(f)
        if not existe or os.stat(ruta).st_size == 0:
            escritor.writerow(["id_partida", "jugador1", "jugador2", "ganador", "turnos_totales", "fecha"])
        escritor.writerow([id_partida, jugador1, jugador2, ganador, turnos_totales, fecha_hoy])

# def guardar_resultado_csv(jugador1, jugador2, ganador, turnos_totales, ruta="historial.csv"):
#     """Anexa el resultado final al archivo compartido historial.csv"""
#     id_partida = 1
#     existe = os.path.exists(ruta)
    
#     # Obtener el último ID si el archivo ya existe
#     if existe:
#         with open(ruta, mode="r", encoding="utf-8") as f:
#             lineas = list(csv.reader(f))
#             if len(lineas) > 1:
#                 try:
#                     id_partida = int(lineas[-1][0]) + 1
#                 except ValueError:
#                     id_partida = len(lineas)

#     fecha_hoy = datetime.now().strftime("%Y-%m-%d")
    
#     with open(ruta, mode="a", newline="", encoding="utf-8") as f:
#         escritor = csv.writer(f)
#         if not existe or os.stat(ruta).st_size == 0:
#             escritor.writerow(["id_partida", "jugador1", "jugador2", "ganador", "turnos_totales", "fecha"])
#         escritor.writerow([id_partida, jugador1, jugador2, ganador, turnos_totales, fecha_hoy])
