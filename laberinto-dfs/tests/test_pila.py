"""
Tests de la PilaDinamica.

Ejecutar desde la raíz del proyecto:
    python -m tests.test_pila

Verifica:
- Comportamiento LIFO (último en entrar, primero en salir)
- Métodos: push, pop, peek, esta_vacia, tamaño, a_lista
- Excepciones en pop/peek sobre pila vacía
"""

import sys
import os

# Agregar el directorio raíz al path para importar los modelos
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.nodo import Nodo
from models.pila_dinamica import PilaDinamica


def separador(titulo):
    print(f"\n{'-' * 40}")
    print(f"  {titulo}")
    print('-' * 40)


def test_pila_basica():
    separador("TEST 1: Comportamiento LIFO basico")

    pila = PilaDinamica()

    assert pila.esta_vacia(), "FALLO: pila recien creada debe estar vacia"
    print("[OK] Pila vacia al crear")

    pila.push((0, 0))
    pila.push((0, 1))
    pila.push((1, 1))

    assert pila.tamaño() == 3, f"FALLO: tamaño esperado 3, obtenido {pila.tamaño()}"
    print(f"[OK] Tamaño correcto: {pila.tamaño()}")

    assert pila.peek() == (1, 1), f"FALLO: peek esperado (1,1), obtenido {pila.peek()}"
    print(f"[OK] Peek sin modificar cima: {pila.peek()}")

    val = pila.pop()
    assert val == (1, 1), f"FALLO: pop esperado (1,1), obtenido {val}"
    print(f"[OK] Pop LIFO correcto: {val}")

    val = pila.pop()
    assert val == (0, 1), f"FALLO: pop esperado (0,1), obtenido {val}"
    print(f"[OK] Pop LIFO correcto: {val}")

    val = pila.pop()
    assert val == (0, 0), f"FALLO: pop esperado (0,0), obtenido {val}"
    print(f"[OK] Pop LIFO correcto: {val}")

    assert pila.esta_vacia(), "FALLO: pila debe estar vacia despues de 3 pops"
    print("[OK] Pila vacia despues de todos los pops")


def test_excepciones():
    separador("TEST 2: Excepciones en pila vacia")

    pila = PilaDinamica()

    try:
        pila.pop()
        print("FALLO: debio lanzar IndexError en pop vacio")
    except IndexError as e:
        print(f"[OK] IndexError en pop vacio: {e}")

    try:
        pila.peek()
        print("FALLO: debio lanzar IndexError en peek vacio")
    except IndexError as e:
        print(f"[OK] IndexError en peek vacio: {e}")


def test_a_lista():
    separador("TEST 3: Serializacion con a_lista()")

    pila = PilaDinamica()
    coords = [(0, 0), (0, 1), (1, 1), (2, 1)]

    for c in coords:
        pila.push(c)

    lista = pila.a_lista()
    assert lista == coords, f"FALLO: orden incorrecto.\nEsperado: {coords}\nObtenido: {lista}"
    print(f"[OK] a_lista() en orden cronologico: {lista}")

    # Verificar que la pila no se modificó
    assert pila.tamaño() == 4, "FALLO: a_lista() no debe modificar la pila"
    print(f"[OK] a_lista() no modifica la pila (tamaño sigue siendo {pila.tamaño()})")


def test_tamaño():
    separador("TEST 4: Contador de tamaño")

    pila = PilaDinamica()
    for i in range(5):
        pila.push((i, i))
        assert pila.tamaño() == i + 1

    print(f"[OK] Tamaño incrementa correctamente hasta {pila.tamaño()}")

    for i in range(5):
        pila.pop()
        assert pila.tamaño() == 4 - i

    print(f"[OK] Tamaño decrementa correctamente hasta {pila.tamaño()}")
    assert pila.esta_vacia()
    print("[OK] Pila vacia al final")


if __name__ == "__main__":
    print("\n" + "=" * 40)
    print("  TESTS -- PilaDinamica")
    print("=" * 40)

    test_pila_basica()
    test_excepciones()
    test_a_lista()
    test_tamaño()

    print("\n" + "=" * 40)
    print("  [OK] TODOS LOS TESTS PASARON")
    print("=" * 40 + "\n")
