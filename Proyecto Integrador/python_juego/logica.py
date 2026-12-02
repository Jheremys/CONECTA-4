import csv
import os
from datetime import datetime

FILAS = 6
COLUMNAS = 7

def crear_tablero():
    return [[0 for _ in range(COLUMNAS)] for _ in range(FILAS)]

def inicializar_cola_turnos():
    return [1, 2]

def obtener_turno_actual(cola_turnos):
    return cola_turnos[0]

def alternar_turno(cola_turnos):
    actual = cola_turnos.pop(0)
    cola_turnos.append(actual)

def colocar_ficha(tablero, col, jugador, pila_movimientos):
    if col < 0 or col >= COLUMNAS:
        return False, -1
    
    f = FILAS - 1
    while f >= 0 and tablero[f][col] != 0:
        f -= 1

    if f >= 0:
        tablero[f][col] = jugador
        pila_movimientos.append((f, col, jugador))  
        return True, f
    
    return False, -1  

def deshacer_jugada(tablero, pila_movimientos, cola_turnos):
    if not pila_movimientos:
        return False
    
    fila, col, jugador_anterior = pila_movimientos.pop()
    tablero[fila][col] = 0
    
    if cola_turnos[0] != jugador_anterior:
        cola_turnos.reverse()
    
    return True

def verificar_victoria(tablero, fila, col, jugador):
    direcciones = [
        (0, 1),   
        (1, 0),  
        (1, 1),   
        (1, -1)   
    ]

    for df, dc in direcciones:
        consecutivas = 1
        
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
    for j in range(COLUMNAS):
        if tablero[0][j] == 0:
            return False
    return True

def guardar_resultado_csv(jugador1, jugador2, ganador, turnos_totales, ruta="historial.csv"):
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
