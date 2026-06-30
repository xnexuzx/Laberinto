class Nodo:
    """
    Bloque fundamental de la Pila Dinámica.

    Cada nodo almacena:
    - dato: una tupla (fila, columna) representando una coordenada del laberinto
    - siguiente: referencia al nodo que está debajo en la pila (None si es el fondo)
    """

    def __init__(self, dato):
        self.dato = dato          # Coordenada: tupla (fila, col)
        self.siguiente = None     # Puntero al nodo anterior en la pila


class PilaDinamica:
    """
    Pila Dinámica implementada con Nodos enlazados.
    La cima de la pila siempre apunta al Nodo más reciente (último en entrar).

    En el algoritmo DFS del laberinto:
    - push() = el personaje avanza a una nueva casilla
    - pop()  = el personaje retrocede (callejón sin salida)
    - peek() = el personaje mira dónde está parado actualmente
    """

    def __init__(self):
        self._cima = None     # Nodo en el tope de la pila
        self._tamaño = 0     # Contador de elementos — O(1) sin recorrer

    def push(self, dato):
        """
        Inserta un nuevo dato en la cima de la pila.
        Crea un nuevo Nodo y lo enlaza sobre el nodo actual.
        """
        nuevo_nodo = Nodo(dato)
        nuevo_nodo.siguiente = self._cima   # El nuevo nodo apunta al anterior tope
        self._cima = nuevo_nodo             # La cima ahora es el nuevo nodo
        self._tamaño += 1

    def pop(self):
        """
        Elimina y devuelve el dato de la cima de la pila (LIFO).
        Si la pila está vacía, lanza una excepción.
        """
        if self.esta_vacia():
            raise IndexError("Pop en pila vacía: no hay camino de retorno")
        dato = self._cima.dato
        self._cima = self._cima.siguiente   # La cima retrocede al nodo anterior
        self._tamaño -= 1
        return dato

    def peek(self):
        """
        Devuelve el dato de la cima SIN eliminarlo.
        Permite al algoritmo saber dónde está el personaje actualmente.
        """
        if self.esta_vacia():
            raise IndexError("Peek en pila vacía")
        return self._cima.dato

    def esta_vacia(self):
        """Retorna True si la pila no tiene elementos."""
        return self._cima is None

    def tamaño(self):
        """Retorna la cantidad de elementos en la pila."""
        return self._tamaño

    def a_lista(self):
        """
        Convierte la pila a una lista Python para poder serializarla a JSON.
        Recorre los nodos desde la cima hacia el fondo.
        """
        resultado = []
        nodo_actual = self._cima
        while nodo_actual is not None:
            resultado.append(nodo_actual.dato)
            nodo_actual = nodo_actual.siguiente
        resultado.reverse()  # Orden cronológico: inicio → salida
        return resultado
