# Laberinto DFS

Proyecto de la materia **Estructura de Datos I** — UAGRM.

Aplicación web que visualiza paso a paso cómo un algoritmo **DFS (Búsqueda en Profundidad)** resuelve un laberinto, usando una **Pila Dinámica de Nodos enlazados** implementada desde cero en Python.

---

## Stack tecnológico

| Capa | Tecnología |
|------|-----------|
| Backend | Python 3 + Flask |
| Frontend | HTML / CSS / JavaScript vanilla |
| Patrón | MVC |
| Estructura de datos central | Pila Dinámica con Nodos (sin librerías nativas) |

---

## Estructura del proyecto

```
laberinto-dfs/
│
├── app.py                          # Punto de entrada Flask (puerto 5000)
├── requirements.txt                # Dependencias del proyecto
│
├── models/
│   ├── pila_dinamica.py            # Clase Nodo + PilaDinamica — núcleo del proyecto
│   ├── laberinto.py                # Clase MapaLaberinto
│   └── laberintos_data.py          # 3 laberintos hardcodeados (7×7, 10×10, 13×13)
│
├── controllers/
│   └── laberinto_controller.py     # Rutas Flask + algoritmo DFS
│
├── static/
│   ├── css/
│   │   ├── index.css               # Estilos globales + pantalla de selección
│   │   └── juego.css               # Estilos globales + tablero y animación
│   └── js/
│       └── juego.js                # Lógica de animación del DFS
│
├── templates/
│   ├── index.html                  # Página de selección de nivel
│   └── juego.html                  # Página del tablero animado
│
├── tests/
│   └── test_pila.py                # Tests de la PilaDinamica
│
└── .venv/                          # Entorno virtual Python (no se sube al repo)
```

---

## Instalación y ejecución

### 1. Clonar el repositorio

```bash
git clone https://github.com/TU_USUARIO/laberinto-dfs.git
cd laberinto-dfs
```

### 2. Crear y activar el entorno virtual

**Windows:**
```bash
python -m venv .venv
.venv\Scripts\activate
```

**Linux / Mac:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Correr el servidor

```bash
python app.py
```

Abrir en el navegador: **http://localhost:5000**

---

## Cómo usar la aplicación

1. En la pantalla de inicio, selecciona un nivel (1, 2 o 3).
2. Presiona **▶ Resolver con DFS**.
3. Observa el punto verde recorriendo el laberinto:
   - **Avanzar** → el punto se mueve a una nueva celda (operación `push`)
   - **Retroceder** → el punto vuelve atrás al encontrar un callejón sin salida (operación `pop`)
4. Al terminar, las celdas de la **ruta correcta** se resaltan en verde.
5. Usa el slider de **Velocidad** para controlar la rapidez de la animación.
6. Presiona **↺ Reiniciar** para volver a empezar.

---

## Niveles disponibles

| Nivel | Tamaño | Dificultad | Pasos DFS | Ruta crítica |
|-------|--------|-----------|-----------|-------------|
| 1 | 7 × 7 | Principiante | 21 pasos | 17 celdas |
| 2 | 10 × 10 | Intermedio | 27 pasos | 27 celdas |
| 3 | 13 × 13 | Avanzado | 37 pasos | 37 celdas |

---

## Estructura de datos: Pila Dinámica

La pila está implementada en `models/pila_dinamica.py`. La clase `Nodo` vive en el mismo archivo como componente interno de la pila.  
**No usa listas, deques, ni ninguna estructura nativa de Python.**

### Clase `Nodo`

```python
class Nodo:
    def __init__(self, dato):
        self.dato = dato       # Coordenada: tupla (fila, col)
        self.siguiente = None  # Referencia al nodo inferior en la pila
```

### Clase `PilaDinamica`

| Método | Complejidad | Descripción |
|--------|-------------|-------------|
| `push(dato)` | O(1) | Inserta en la cima — el personaje avanza |
| `pop()` | O(1) | Extrae la cima (LIFO) — el personaje retrocede |
| `peek()` | O(1) | Consulta la cima sin extraer |
| `esta_vacia()` | O(1) | True si no hay elementos |
| `tamaño()` | O(1) | Cantidad de elementos |
| `a_lista()` | O(n) | Solo para serializar a JSON (no se usa en la lógica DFS) |

---

## Algoritmo DFS

El algoritmo se encuentra en `controllers/laberinto_controller.py`, función `_ejecutar_dfs(mapa)`.

```
1. Push(inicio) → marcar como visitado
2. Mientras la pila no esté vacía:
   a. actual = peek()
   b. Si actual == salida → RESUELTO, terminar
   c. Si hay vecino libre no visitado → push(vecino), marcar visitado
   d. Si no hay vecinos → pop() (backtracking)
3. Si la pila queda vacía → SIN SOLUCIÓN
```

Al finalizar, la pila contiene **únicamente** las coordenadas de la ruta correcta (inicio → salida). Los callejones fueron eliminados con `pop` durante el backtracking.

### Formato de respuesta de la API

```
GET /api/resolver/<nivel>
```

```json
{
  "resuelto": true,
  "pasos": [
    {"tipo": "push", "coord": [0, 0]},
    {"tipo": "push", "coord": [1, 0]},
    {"tipo": "pop",  "coord": [1, 0], "retrocede_a": [0, 0]},
    ...
  ],
  "ruta_critica": [[0,0], [1,0], ...],
  "total_pasos": 21,
  "longitud_ruta": 17,
  "mapa": { ... }
}
```

> El campo `retrocede_a` en los pasos `pop` indica a dónde retrocede el personaje visualmente (la nueva cima de la pila tras el pop).

---

## Tests

```bash
# Desde la raíz del proyecto, con el venv activo
python -m tests.test_pila
```

Verifica:
- Comportamiento LIFO (`push` / `pop` / `peek`)
- Excepciones en pila vacía (`IndexError`)
- Serialización con `a_lista()` en orden cronológico
- Contador de tamaño (`tamaño()`)

---

## Rutas disponibles

| Ruta | Método | Descripción |
|------|--------|-------------|
| `/` | GET | Página de selección de nivel |
| `/juego/<nivel>` | GET | Página del tablero para el nivel 1, 2 o 3 |
| `/api/resolver/<nivel>` | GET | API — ejecuta DFS y devuelve JSON |

---

## Representación del laberinto

El laberinto se representa como una **matriz binaria**:
- `0` → celda libre (el personaje puede pasar)
- `1` → pared (bloqueado)

El punto de **inicio** y la **salida** se definen como parámetros separados (tuplas de coordenadas), no dentro de la matriz. Esto permite colocarlos en cualquier celda libre, no solo en las esquinas.

```python
MapaLaberinto(
    nombre="Nivel 1 — Principiante",
    grid=GRID_NIVEL_1,   # Solo 0s y 1s
    inicio=(0, 0),        # Cualquier celda libre
    salida=(6, 6)         # Cualquier celda libre
)
```

---

## Defensa técnica (preguntas frecuentes)

**¿Por qué Pila Dinámica y no Estática?**  
Porque la longitud del camino en un laberinto es desconocida en tiempo de ejecución. Una pila estática requeriría un tope arbitrario. La dinámica crece y se encoge exactamente con el recorrido del algoritmo, sin desperdiciar memoria.

**¿Qué hay en la pila cuando termina el algoritmo?**  
Solo las coordenadas de la ruta correcta, en orden inicio → salida. Los callejones fueron eliminados con `pop` durante el backtracking.

**¿Por qué usas `set` para `visitados` y no una estructura personalizada?**  
`visitados` es un auxiliar para evitar ciclos infinitos, no la estructura del proyecto. Un `set` tiene búsqueda O(1), que es lo óptimo para ese propósito. La Pila es la estructura que demuestra el dominio de la materia.

**¿Qué hace `a_lista()`?**  
Es solo una utilidad de salida para serializar la pila a JSON y enviársela al navegador. La lógica DFS nunca usa listas de Python internamente.
