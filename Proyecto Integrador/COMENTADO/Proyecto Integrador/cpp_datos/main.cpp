#include "nodo.h"

int main() {
    cout << "=============================================================" << endl;
    cout << "      MODULO DE DATOS Y ESTRUCTURAS DINAMICAS (C++)          " << endl;
    cout << "=============================================================" << endl;

    // 1. Lectura del CSV y construcción de la Lista Enlazada Dinámica
    string rutaHistorial;
    NodoPartida* listaPartidas = cargarHistorial("", &rutaHistorial);

    if (rutaHistorial.empty()) {
        cout << "[ERROR] No se pudo inicializar el modulo de datos." << endl;
        return 1;
    }

    // ranking.csv se guarda en la misma carpeta que historial.csv (python_juego/)
    string rutaRanking = rutaRankingJuntoA(rutaHistorial);

    if (listaPartidas == nullptr) {
        // El historial existe pero todavia no tiene partidas: ranking.csv solo con encabezado
        escribirRanking(nullptr, rutaRanking);
        cout << "[OK] Historial sin partidas. Se genero un ranking.csv vacio." << endl;
        return 0;
    }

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

    // 5.1 Escritura de la tabla ordenada en ranking.csv (Python lo lee y lo muestra)
    bool guardado = escribirRanking(listaRanking, rutaRanking);

    // 6. Liberación explícita de la memoria RAM (Heap)
    liberarPartidas(listaPartidas);
    liberarRanking(listaRanking);
    pilaHistorial.liberar();

    if (!guardado) {
        cout << "[ERROR] No se pudo escribir ranking.csv." << endl;
        return 1;
    }

    cout << "[OK] Modulo ejecutado sin errores. Memoria Heap liberada." << endl;
    return 0;
}
