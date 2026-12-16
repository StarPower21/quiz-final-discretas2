# Integrante1: Dayan Stefany Marulanda Pulido – 202477427
# Integrante2: Schneider Álvarez Gil – 202569328
# Integrante3: Juan Alejandro Marquez – 202559853
#
# Docente: Luis Germán Toro Pareja
# Número de grupo: 51
# Laboratorio 5 (Quiz final)

# Propósito: pruebas automatizadas de la implementación de Dijkstra.
#
# Cómo ejecutar (desde la carpeta raíz del proyecto):
#   python -m unittest discover -s pruebas -v

import os
import sys
import unittest

# Permite importar los módulos de la carpeta src/.
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from grafo import crear_grafo_original, construir_grafo, agregar_vertice, cambiar_peso
from dijkstra import dijkstra, dijkstra_heap, INFINITO
from tabla_iteraciones import dijkstra_con_iteraciones

# Las dos versiones deben dar los mismos resultados, así que se prueban ambas.
VERSIONES = [dijkstra, dijkstra_heap]


# Descripción de la función: suma los pesos de las aristas de una ruta, para
#   verificar que el costo reportado coincide con la ruta reportada.
# Parámetros:
#   grafo -> diccionario de listas de adyacencia.
#   ruta  -> lista de vértices consecutivos.
# Resultado: suma de los pesos de la ruta.
# Ejemplo: costo_de_ruta(g, ["P", "B", "D"]) -> 520 + 220 = 740
def costo_de_ruta(grafo, ruta):
    total = 0
    for i in range(len(ruta) - 1):
        u = ruta[i]
        v = ruta[i + 1]
        peso = None
        for vecino, p in grafo[u]:
            if vecino == v:
                peso = p
        if peso is None:
            raise AssertionError(f"La ruta usa la arista {u}–{v}, que no existe.")
        total += peso
    return total


class PruebasDijkstra(unittest.TestCase):

    # Descripción: ruta P -> V del grafo original; debe coincidir con la
    #   solución manual (P-B-D-F-V, costo 1310).
    # Ejemplo: dijkstra(g, "P", "V") -> ["P", "B", "D", "F", "V"], 1310
    def test_ruta_p_v(self):
        for algoritmo in VERSIONES:
            with self.subTest(algoritmo=algoritmo.__name__):
                r = algoritmo(crear_grafo_original(), "P", "V")
                self.assertTrue(r["existe_ruta"])
                self.assertEqual(r["ruta"], ["P", "B", "D", "F", "V"])
                self.assertEqual(r["costo"], 1310)
                self.assertEqual(r["predecesores"]["V"], "F")
                self.assertEqual(r["predecesores"]["F"], "D")
                self.assertEqual(r["predecesores"]["D"], "B")
                self.assertEqual(r["predecesores"]["B"], "P")
                self.assertEqual(r["orden_extraccion"][0], "P")
                self.assertEqual(r["orden_extraccion"][-1], "V")
                self.assertEqual(r["nodos_extraidos"], len(r["orden_extraccion"]))
                self.assertGreater(r["relajaciones_exitosas"], 0)

    # Descripción: otros pares origen/destino (no solo P y V).
    # Ejemplo: dijkstra(g, "V", "P") -> costo 1310 (grafo no dirigido)
    def test_varios_origenes_y_destinos(self):
        casos = [
            ("V", "P", 1310),
            ("A", "E", 900),    # A-D-E = 600+300
            ("C", "V", 820),    # C-D-F-V = 250+180+390
            ("B", "F", 400),    # B-D-F = 220+180
            ("P", "C", 750),    # P-A-C = 350+400
            ("D", "D", 0),      # origen igual a destino
        ]
        for algoritmo in VERSIONES:
            for origen, destino, costo_esperado in casos:
                with self.subTest(algoritmo=algoritmo.__name__,
                                  origen=origen, destino=destino):
                    g = crear_grafo_original()
                    r = algoritmo(g, origen, destino)
                    self.assertTrue(r["existe_ruta"])
                    self.assertEqual(r["costo"], costo_esperado)
                    self.assertEqual(r["ruta"][0], origen)
                    self.assertEqual(r["ruta"][-1], destino)
                    self.assertEqual(costo_de_ruta(g, r["ruta"]), costo_esperado)

    # Descripción: si hay varias rutas óptimas se acepta cualquiera. En el
    #   grafo original no hay empates, así que se usa un cuadrado pequeño
    #   donde A-B-D y A-C-D cuestan lo mismo; se valida por costo.
    # Ejemplo: dijkstra(cuadrado, "A", "D") -> costo 2, ruta A-B-D o A-C-D
    def test_empate_acepta_cualquier_ruta_optima(self):
        cuadrado = construir_grafo([
            ("A", "B", 1), ("B", "D", 1),
            ("A", "C", 1), ("C", "D", 1),
        ])
        for algoritmo in VERSIONES:
            with self.subTest(algoritmo=algoritmo.__name__):
                r = algoritmo(cuadrado, "A", "D")
                self.assertEqual(r["costo"], 2)
                self.assertIn(r["ruta"], [["A", "B", "D"], ["A", "C", "D"]])

    # Descripción: destino inalcanzable (vértice Z sin aristas).
    # Ejemplo: dijkstra(g, "P", "Z") -> existe_ruta False, ruta [], costo inf
    def test_destino_inalcanzable(self):
        for algoritmo in VERSIONES:
            with self.subTest(algoritmo=algoritmo.__name__):
                g = crear_grafo_original()
                agregar_vertice(g, "Z")
                r = algoritmo(g, "P", "Z")
                self.assertFalse(r["existe_ruta"])
                self.assertEqual(r["ruta"], [])
                self.assertEqual(r["costo"], INFINITO)
                self.assertIsNone(r["predecesores"]["Z"])

    # Descripción: Dijkstra rechaza grafos con pesos negativos.
    # Ejemplo: grafo con arista A–B de peso -5 -> ValueError
    def test_rechaza_pesos_negativos(self):
        g = {
            "A": [("B", -5)],
            "B": [("A", -5), ("C", 2)],
            "C": [("B", 2)],
        }
        for algoritmo in VERSIONES:
            with self.subTest(algoritmo=algoritmo.__name__):
                with self.assertRaises(ValueError):
                    algoritmo(g, "A", "C")

    # Descripción: un vértice que no existe en el grafo da un error claro.
    # Ejemplo: dijkstra(g, "P", "X") -> ValueError
    def test_vertice_inexistente(self):
        for algoritmo in VERSIONES:
            with self.subTest(algoritmo=algoritmo.__name__):
                with self.assertRaises(ValueError):
                    algoritmo(crear_grafo_original(), "P", "X")

    # Descripción: cambio controlado de peso. Si D–F sube a 500, la ruta P -> V
    #   cambia a P-B-E-V con costo 520+500+350 = 1370.
    # Ejemplo: cambiar_peso(g, "D", "F", 500); dijkstra(g, "P", "V") -> 1370
    def test_cambio_de_peso(self):
        for algoritmo in VERSIONES:
            with self.subTest(algoritmo=algoritmo.__name__):
                g = crear_grafo_original()
                cambiar_peso(g, "D", "F", 500)
                r = algoritmo(g, "P", "V")
                self.assertEqual(r["costo"], 1370)
                self.assertEqual(r["ruta"], ["P", "B", "E", "V"])

    # Descripción: la versión lineal y la de heapq deben dar el mismo costo
    #   para todos los pares del grafo original.
    # Ejemplo: dijkstra(g, u, v)["costo"] == dijkstra_heap(g, u, v)["costo"]
    def test_lineal_y_heap_coinciden(self):
        g = crear_grafo_original()
        for origen in g:
            for destino in g:
                with self.subTest(origen=origen, destino=destino):
                    a = dijkstra(g, origen, destino)
                    b = dijkstra_heap(g, origen, destino)
                    self.assertEqual(a["costo"], b["costo"])

    # Descripción: la tabla de iteraciones debe reproducir la solución
    #   manual de P -> V y terminar igual que dijkstra().
    # Ejemplo: orden de fijación P, A, B, D, C, F, E, V
    def test_tabla_de_iteraciones(self):
        g = crear_grafo_original()
        resultado, iteraciones = dijkstra_con_iteraciones(g, "P", "V")
        referencia = dijkstra(g, "P", "V")
        self.assertEqual(resultado["ruta"], referencia["ruta"])
        self.assertEqual(resultado["costo"], referencia["costo"])
        self.assertEqual(resultado["predecesores"], referencia["predecesores"])
        self.assertEqual([it["seleccionado"] for it in iteraciones[1:]],
                         referencia["orden_extraccion"])
        self.assertEqual(iteraciones[0]["distancias"]["P"], 0)
        self.assertEqual(iteraciones[1]["mejoras"], ["A", "B"])
        self.assertEqual(iteraciones[-1]["seleccionado"], "V")


if __name__ == "__main__":
    unittest.main()
