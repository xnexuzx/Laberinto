from flask import render_template, jsonify
from models.laberintos_data import LABERINTOS
from models.pila_dinamica import PilaDinamica


# ──────────────────────────────────────────────
# RUTAS (Vista)
# ──────────────────────────────────────────────

def index():
    """Ruta raíz: página de selección de nivel."""
    niveles = [
        {"id": k, "nombre": v.nombre, "filas": v.filas, "columnas": v.columnas}
        for k, v in LABERINTOS.items()
    ]
    return render_template("index.html", niveles=niveles)


def juego(nivel):
    """Ruta del juego: sirve la página con el tablero del laberinto elegido."""
    if nivel not in LABERINTOS:
        return "Nivel no encontrado", 404
    mapa = LABERINTOS[nivel]
    return render_template("juego.html", mapa=mapa.a_dict(), nivel=nivel)


# ──────────────────────────────────────────────
# API — DFS
# ──────────────────────────────────────────────

def api_resolver(nivel):
    """
    Ejecuta el algoritmo DFS sobre el laberinto indicado.

    Devuelve un JSON con:
    - 'pasos': lista de cada movimiento del algoritmo (push/pop) para la animación
    - 'ruta_critica': coordenadas exactas de la ruta correcta (contenido final de la pila)
    - 'resuelto': True si encontró salida, False si no hay camino
    - 'mapa': datos del laberinto para que el frontend pueda dibujarlo
    """
    if nivel not in LABERINTOS:
        return jsonify({"error": "Nivel no encontrado"}), 404

    mapa = LABERINTOS[nivel]
    pasos, ruta_critica, resuelto = _ejecutar_dfs(mapa)

    return jsonify({
        "resuelto": resuelto,
        "pasos": pasos,
        "ruta_critica": ruta_critica,
        "total_pasos": len(pasos),
        "longitud_ruta": len(ruta_critica),
        "mapa": mapa.a_dict()
    })


def _ejecutar_dfs(mapa):
    """
    Algoritmo DFS (Búsqueda en Profundidad) usando la PilaPersonalizada.

    Lógica:
    1. Se apila la coordenada de inicio.
    2. En cada iteración: se mira la cima (peek) para saber dónde estamos.
    3. Si llegamos a la salida: terminamos exitosamente.
    4. Si hay un vecino libre no visitado: se apila (avanzar).
    5. Si no hay vecinos disponibles: se desapila (retroceder / backtracking).
    6. Si la pila queda vacía sin llegar a la meta: no hay solución.

    Registro de pasos:
    - push: registra la coordenada donde se avanza
    - pop: registra la coordenada sacada Y 'retrocede_a' (nueva cima),
           que es lo que el frontend usa para mover el personaje hacia atrás.

    Retorna: (pasos, ruta_critica, resuelto)
    """
    pila = PilaDinamica()
    visitados = set()   # Auxiliar para no volver a celdas ya exploradas (O(1) de búsqueda)
    pasos = []          # Historial completo para la animación

    # Orden de exploración: Arriba, Abajo, Izquierda, Derecha
    DIRECCIONES = [(-1, 0), (1, 0), (0, -1), (0, 1)]

    # Paso 1: Colocar el punto de inicio en la pila
    coord_inicio = mapa.inicio
    pila.push(coord_inicio)
    visitados.add(coord_inicio)
    pasos.append({"tipo": "push", "coord": list(coord_inicio)})

    resuelto = False

    # Paso 2: Bucle principal — mientras haya caminos por explorar
    while not pila.esta_vacia():

        actual = pila.peek()  # ¿Dónde estamos?

        # Paso 3: ¿Llegamos a la salida?
        if actual == mapa.salida:
            resuelto = True
            break

        # Paso 4: Buscar un vecino libre no visitado
        encontro_vecino = False
        fila_actual, col_actual = actual

        for df, dc in DIRECCIONES:
            nueva_fila = fila_actual + df
            nueva_col  = col_actual + dc
            nueva_coord = (nueva_fila, nueva_col)

            if mapa.es_valida(nueva_fila, nueva_col) and nueva_coord not in visitados:
                # Avanzar: apilar nueva coordenada
                visitados.add(nueva_coord)
                pila.push(nueva_coord)
                pasos.append({"tipo": "push", "coord": list(nueva_coord)})
                encontro_vecino = True
                break  # Solo avanzar en una dirección por iteración (DFS puro)

        # Paso 5: Si no hay vecinos → callejón sin salida → retroceder
        if not encontro_vecino:
            coord_sacada = pila.pop()
            # 'retrocede_a' indica a dónde retrocede el personaje visualmente
            retrocede_a = list(pila.peek()) if not pila.esta_vacia() else None
            pasos.append({
                "tipo": "pop",
                "coord": list(coord_sacada),
                "retrocede_a": retrocede_a
            })

    # Paso 6: La pila contiene la ruta crítica (o está vacía si no hay solución)
    ruta_critica = pila.a_lista()

    return pasos, ruta_critica, resuelto
