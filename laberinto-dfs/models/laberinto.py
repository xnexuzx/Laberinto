class MapaLaberinto:
    """
    Representa el mapa de un laberinto como una matriz bidimensional.

    Convención de celdas:
    - 0 = pasillo libre (el personaje puede pasar)
    - 1 = pared (bloqueado)

    La matriz es estrictamente binaria. El inicio y la salida se definen
    como parámetros separados (tuplas de coordenadas), no dentro del grid.
    Pueden estar en cualquier celda libre, no necesariamente en las esquinas.
    """

    def __init__(self, nombre, grid, inicio, salida):
        self.nombre = nombre          # Ej: "Nivel 1 — Principiante"
        self.grid = grid              # Lista de listas: la matriz 2D
        self.inicio = inicio          # Tupla (fila, col) del punto de partida
        self.salida = salida          # Tupla (fila, col) del punto de llegada
        self.filas = len(grid)
        self.columnas = len(grid[0])

    def es_valida(self, fila, col):
        """Verifica si una coordenada está dentro de los límites y no es pared."""
        return (0 <= fila < self.filas and
                0 <= col < self.columnas and
                self.grid[fila][col] == 0)

    def a_dict(self):
        """Serializa el mapa a diccionario para enviarlo al frontend como JSON."""
        return {
            "nombre": self.nombre,
            "grid": self.grid,
            "inicio": list(self.inicio),
            "salida": list(self.salida),
            "filas": self.filas,
            "columnas": self.columnas
        }
