#include "nodo.h"

int main() {
    cout << "=============================================================" << endl;
    cout << "      MODULO DE DATOS Y ESTRUCTURAS DINAMICAS (C++)          " << endl;
    cout << "=============================================================" << endl;

    // 1. Lectura del CSV y construcción de la Lista Enlazada Dinámica
    NodoPartida* listaPartidas = cargarHistorial();

    if (listaPartidas != nullptr) {
        // 2. Carga e implementación explícita de la Pila Dinámica (Stack)
        PilaPartidas pilaHistorial;
        cargarPilaHistorial(listaPartidas, pilaHistorial);

        // Mostrar demostración del comportamiento de la Pila Dinámica
        mostrarPilaReciente(pilaHistorial);

        // 3. Generación de la Lista Enlazada de Ranking
        NodoRanking* listaRanking = generarRanking(listaPartidas);

        // 4. Algoritmo de Ordenamiento Dinámico (Insertion Sort)
        ordenarRanking(listaRanking);

        // 5. Despliegue de la Tabla de Posiciones Final
        mostrarRanking(listaRanking);

        // 6. Liberación explícita de la memoria RAM (Heap)
        liberarPartidas(listaPartidas);
        liberarRanking(listaRanking);
        pilaHistorial.liberar();

        cout << "[OK] Modulo ejecutado sin errores. Memoria Heap liberada." << endl;
    } else {
        cout << "[ERROR] No se pudo inicializar el modulo de datos." << endl;
    }

    return 0;
}