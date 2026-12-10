#include "nodo.h"

// 1. Carga las partidas buscando automáticamente la ubicación del archivo CSV
NodoPartida* cargarHistorial(string rutaEspecifica, string* rutaUsada) {
    vector<string> rutasPosibles;

    if (!rutaEspecifica.empty()) {
        rutasPosibles.push_back(rutaEspecifica);
    }
    rutasPosibles.push_back("../python_juego/historial.csv"); // Ejecución dentro de cpp_datos/
    rutasPosibles.push_back("python_juego/historial.csv");    // Ejecución desde la raíz del proyecto
    rutasPosibles.push_back("historial.csv");                 // Mismo directorio

    ifstream archivo;
    string rutaEncontrada = "";

    for (const string& ruta : rutasPosibles) {
        archivo.open(ruta);
        if (archivo.is_open()) {
            rutaEncontrada = ruta;
            break;
        }
    }

    if (rutaEncontrada.empty()) {
        cout << "[ERROR] No se pudo encontrar 'historial.csv' en las rutas esperadas." << endl;
        return nullptr;
    }

    cout << "[OK] Historial cargado desde: " << rutaEncontrada << endl;
    if (rutaUsada != nullptr) *rutaUsada = rutaEncontrada; // main usa esta ruta para guardar ranking.csv al lado

    string linea;
    getline(archivo, linea); // Omitir cabecera del CSV

    NodoPartida* cabeza = nullptr;

    while (getline(archivo, linea)) {
        // Python (csv) puede guardar con \r\n: se quita el \r para que no quede pegado al ultimo campo
        if (!linea.empty() && linea.back() == '\r') linea.pop_back();
        if (linea.empty()) continue;

        stringstream ss(linea);
        string temp;
        Partida p;

        try {
            getline(ss, temp, ','); p.id_partida = stoi(temp);
            getline(ss, p.jugador1, ',');
            getline(ss, p.jugador2, ',');
            getline(ss, p.ganador, ',');
            getline(ss, temp, ','); p.turnos_totales = stoi(temp);
            getline(ss, p.fecha, ',');
            if (ss.fail()) continue; // faltan campos en la linea: se salta
        } catch (...) {
            continue; // linea danada o incompleta: se salta en vez de cerrar el programa
        }

        // Inserción en Lista Enlazada Dinámica en memoria Heap
        NodoPartida* nuevo = new NodoPartida;
        nuevo->datos = p;
        nuevo->siguiente = cabeza;
        cabeza = nuevo;
    }

    archivo.close();
    return cabeza;
}

// 2. Apila las partidas en la Pila Dinámica (LIFO) para cumplir el requisito explícito
void cargarPilaHistorial(NodoPartida* cabezaPartidas, PilaPartidas& pila) {
    NodoPartida* aux = cabezaPartidas;
    while (aux != nullptr) {
        pila.push(aux->datos);
        aux = aux->siguiente;
    }
}

// 3. Busca si un jugador ya está registrado en la lista del ranking
NodoRanking* buscarJugador(NodoRanking* cabeza, const string& nombre) {
    NodoRanking* aux = cabeza;
    while (aux != nullptr) {
        if (aux->nombre_jugador == nombre) return aux;
        aux = aux->siguiente;
    }
    return nullptr;
}

// 4. Consolida las métricas del historial en la lista enlazada NodoRanking
NodoRanking* generarRanking(NodoPartida* cabezaPartidas) {
    NodoRanking* cabezaRanking = nullptr;
    NodoPartida* p = cabezaPartidas;

    while (p != nullptr) {
        string jugadores[2] = {p->datos.jugador1, p->datos.jugador2};

        for (int i = 0; i < 2; i++) {
            string jug = jugadores[i];
            if (jug == "Empate" || jug.empty()) continue;

            NodoRanking* existente = buscarJugador(cabezaRanking, jug);

            if (existente == nullptr) {
                NodoRanking* nuevo = new NodoRanking;
                nuevo->nombre_jugador = jug;
                nuevo->victorias = (p->datos.ganador == jug) ? 1 : 0;
                nuevo->partidas_jugadas = 1;
                nuevo->suma_turnos = p->datos.turnos_totales;
                nuevo->promedio_turnos = 0.0;
                nuevo->siguiente = cabezaRanking;
                cabezaRanking = nuevo;
            } else {
                existente->partidas_jugadas++;
                existente->suma_turnos += p->datos.turnos_totales;
                if (p->datos.ganador == jug) {
                    existente->victorias++;
                }
            }
        }
        p = p->siguiente;
    }

    // Calcular el promedio de turnos requeridos por partida
    NodoRanking* r = cabezaRanking;
    while (r != nullptr) {
        if (r->partidas_jugadas > 0) {
            r->promedio_turnos = static_cast<double>(r->suma_turnos) / r->partidas_jugadas;
        }
        r = r->siguiente;
    }

    return cabezaRanking;
}

// 5. Algoritmo de Ordenamiento por Inserción (Insertion Sort) sobre punteros enlazados
void ordenarRanking(NodoRanking*& cabeza) {
    if (cabeza == nullptr || cabeza->siguiente == nullptr) return;

    NodoRanking* ordenada = nullptr;
    NodoRanking* actual = cabeza;

    while (actual != nullptr) {
        NodoRanking* siguiente = actual->siguiente;

        // Criterio 1: Mayor victorias | Criterio 2: Menor promedio de turnos (desempate)
        if (ordenada == nullptr ||
            actual->victorias > ordenada->victorias ||
            (actual->victorias == ordenada->victorias && actual->promedio_turnos < ordenada->promedio_turnos)) {
            actual->siguiente = ordenada;
            ordenada = actual;
        } else {
            NodoRanking* temp = ordenada;
            while (temp->siguiente != nullptr &&
                  (temp->siguiente->victorias > actual->victorias ||
                  (temp->siguiente->victorias == actual->victorias && temp->siguiente->promedio_turnos <= actual->promedio_turnos))) {
                temp = temp->siguiente;
            }
            actual->siguiente = temp->siguiente;
            temp->siguiente = actual;
        }
        actual = siguiente;
    }
    cabeza = ordenada;
}

// 6. Muestra por consola el comportamiento de la Pila Dinámica (LIFO)
void mostrarPilaReciente(PilaPartidas& pila) {
    cout << "\n=============================================================\n";
    cout << "        HISTORIAL RECIENTE (Demostracion de Pila LIFO)      \n";
    cout << "=============================================================\n";

    Partida p;
    int contador = 1;
    PilaPartidas copia;
    while (pila.pop(p)) {
        cout << contador++ << ". Partida ID: " << p.id_partida
             << " | " << p.jugador1 << " vs " << p.jugador2
             << " | Ganador: " << p.ganador
             << " | Turnos: " << p.turnos_totales
             << " | Fecha: " << p.fecha << endl;
        copia.push(p);
    }
    // Restaurar elementos a la pila original
    while (copia.pop(p)) {
        pila.push(p);
    }
}

// 7. Muestra la Tabla de Ranking Ordenada
void mostrarRanking(NodoRanking* cabeza) {
    cout << "\n=============================================================\n";
    cout << "             TABLA DE POSICIONES Y RANKING (C++)             \n";
    cout << "=============================================================\n";
    cout << left << setw(10) << "Posicion"
         << setw(18) << "Jugador"
         << setw(12) << "Victorias"
         << setw(12) << "Partidas"
         << setw(15) << "Prom. Turnos" << endl;
    cout << "-------------------------------------------------------------\n";

    NodoRanking* aux = cabeza;
    int pos = 1;
    while (aux != nullptr) {
        cout << left << setw(10) << pos++
             << setw(18) << aux->nombre_jugador
             << setw(12) << aux->victorias
             << setw(12) << aux->partidas_jugadas
             << fixed << setprecision(2) << setw(15) << aux->promedio_turnos << endl;
        aux = aux->siguiente;
    }
    cout << "=============================================================\n\n";
}

// 8. Liberación explícita de la memoria Heap
void liberarPartidas(NodoPartida*& cabeza) {
    while (cabeza != nullptr) {
        NodoPartida* temp = cabeza;
        cabeza = cabeza->siguiente;
        delete temp;
    }
}

void liberarRanking(NodoRanking*& cabeza) {
    while (cabeza != nullptr) {
        NodoRanking* temp = cabeza;
        cabeza = cabeza->siguiente;
        delete temp;
    }
}

// 9. Ruta de ranking.csv: la MISMA carpeta donde se encontro historial.csv
string rutaRankingJuntoA(const string& rutaHistorial) {
    size_t pos = rutaHistorial.find_last_of("/\\");
    if (pos == string::npos) return "ranking.csv";
    return rutaHistorial.substr(0, pos + 1) + "ranking.csv";
}

// 10. Escribe la lista de ranking (ya ordenada) en ranking.csv para que Python la lea
bool escribirRanking(NodoRanking* cabeza, const string& rutaRanking) {
    ofstream archivo(rutaRanking);
    if (!archivo.is_open()) {
        cout << "[ERROR] No se pudo crear: " << rutaRanking << endl;
        return false;
    }

    archivo << "posicion,jugador,victorias,partidas,promedio_turnos\n";

    NodoRanking* aux = cabeza;
    int pos = 1;
    while (aux != nullptr) {
        archivo << pos++ << ","
                << aux->nombre_jugador << ","
                << aux->victorias << ","
                << aux->partidas_jugadas << ","
                << fixed << setprecision(2) << aux->promedio_turnos << "\n";
        aux = aux->siguiente;
    }

    archivo.close();
    cout << "[OK] Ranking guardado en: " << rutaRanking << endl;
    return true;
}
