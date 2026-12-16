# Integrante1: Dayan Stefany Marulanda Pulido – 202477427
# Integrante2: Schneider Álvarez Gil – 202569328
# Integrante3: Juan Alejandro Marquez – 202559853
#
# Docente: Luis Germán Toro Pareja
# Número de grupo: 51
# Laboratorio 5 (Quiz final)

# Propósito: mostrar paso a paso cómo Dijkstra resuelve la ruta P -> V del
# grafo original, con la misma tabla de iteraciones que se hace a mano.
#
# Cada fila de la tabla es una iteración:
#   - "Seleccionado": vértice no fijado con menor distancia provisional, que
#     queda fijado (distancia definitiva) en esa iteración.
#   - Una columna por vértice con "distancia (predecesor)" después de relajar
#     las aristas del vértice seleccionado.
#       * marca el vértice que se fija en esa iteración.
#       — indica que el vértice ya estaba fijado en una iteración anterior.
#       ∞ indica que el vértice todavía no ha sido alcanzado.
#   - "Mejoras": vecinos cuya distancia mejoró (relajaciones exitosas).
# La iteración 0 es la inicialización: distancia 0 al origen e infinito a
# los demás.
#
# La tabla también se guarda en resultados/tabla_iteraciones.csv.
#
# Cómo ejecutar (desde la carpeta raíz del proyecto):
#   python src/tabla_iteraciones.py

import csv
import os
import sys

from dijkstra import INFINITO, armar_resultado, dijkstra, validar_entrada
from grafo import crear_grafo_original

ARCHIVO_TABLA = os.path.join(os.path.dirname(__file__), "..", "resultados",
                             "tabla_iteraciones.csv")


# Descripción de la función: ejecuta Dijkstra con selección lineal (los
#   mismos pasos que dijkstra en dijkstra.py) y guarda una foto del estado
#   en cada iteración para poder construir la tabla.
# Parámetros:
#   grafo   -> diccionario de listas de adyacencia, pesos >= 0.
#   origen  -> vértice de partida (str).
#   destino -> vértice de llegada (str).
# Resultado: tupla (resultado, iteraciones). resultado es el mismo
#   diccionario que devuelve dijkstra; iteraciones es una lista de
#   diccionarios con las claves numero, seleccionado, fijados_antes,
#   distancias, predecesores y mejoras.
# Ejemplo: _, its = dijkstra_con_iteraciones(crear_grafo_original(), "P", "V")
#          -> its[1]["seleccionado"] = "P", its[1]["mejoras"] = ["A", "B"]
def dijkstra_con_iteraciones(grafo, origen, destino):
    validar_entrada(grafo, origen, destino)

    distancias = {}
    predecesores = {}
    for vertice in grafo:
        distancias[vertice] = INFINITO
        predecesores[vertice] = None
    distancias[origen] = 0

    fijados = set()
    orden_extraccion = []
    relajaciones_exitosas = 0

    # Iteración 0: estado inicial, antes de seleccionar cualquier vértice.
    iteraciones = [{
        "numero": 0,
        "seleccionado": None,
        "fijados_antes": set(),
        "distancias": dict(distancias),
        "predecesores": dict(predecesores),
        "mejoras": [],
    }]

    while len(fijados) < len(grafo):
        actual = None
        menor = INFINITO
        for vertice in grafo:
            if vertice not in fijados and distancias[vertice] < menor:
                menor = distancias[vertice]
                actual = vertice
        if actual is None:
            break

        fijados_antes = set(fijados)
        fijados.add(actual)
        orden_extraccion.append(actual)

        mejoras = []
        if actual != destino:
            for vecino, peso in grafo[actual]:
                if vecino in fijados:
                    continue
                nueva_distancia = distancias[actual] + peso
                if nueva_distancia < distancias[vecino]:
                    distancias[vecino] = nueva_distancia
                    predecesores[vecino] = actual
                    relajaciones_exitosas += 1
                    mejoras.append(vecino)

        # Se copian los diccionarios para que la foto no cambie después.
        iteraciones.append({
            "numero": len(orden_extraccion),
            "seleccionado": actual,
            "fijados_antes": fijados_antes,
            "distancias": dict(distancias),
            "predecesores": dict(predecesores),
            "mejoras": mejoras,
        })

        if actual == destino:
            break

    resultado = armar_resultado(origen, destino, distancias, predecesores,
                                orden_extraccion, relajaciones_exitosas)
    return resultado, iteraciones


# Descripción de la función: texto de la celda de un vértice en una fila
#   de la tabla.
# Parámetros:
#   iteracion -> diccionario de una iteración (de dijkstra_con_iteraciones).
#   vertice   -> vértice de la columna (str).
# Resultado: texto como "740 (B)*", "350 (P)", "∞" o "—".
# Ejemplo: celda(its[2], "D") -> "740 (B)"
def celda(iteracion, vertice):
    if vertice in iteracion["fijados_antes"]:
        return "—"
    distancia = iteracion["distancias"][vertice]
    if distancia == INFINITO:
        return "∞"
    predecesor = iteracion["predecesores"][vertice] or "-"
    texto = f"{distancia} ({predecesor})"
    if vertice == iteracion["seleccionado"]:
        texto += "*"
    return texto


# Descripción de la función: convierte las iteraciones en filas de texto,
#   con el encabezado como primera fila.
# Parámetros:
#   grafo       -> diccionario de listas de adyacencia (da el orden de las
#                  columnas).
#   iteraciones -> lista devuelta por dijkstra_con_iteraciones.
# Resultado: lista de listas de str.
# Ejemplo: filas_tabla(g, its)[0]
#          -> ["Iteración", "Seleccionado", "P", "A", ..., "Mejoras"]
def filas_tabla(grafo, iteraciones):
    vertices = list(grafo)
    filas = [["Iteración", "Seleccionado"] + vertices + ["Mejoras"]]
    for iteracion in iteraciones:
        fila = [str(iteracion["numero"]), iteracion["seleccionado"] or "-"]
        fila += [celda(iteracion, v) for v in vertices]
        fila.append(", ".join(iteracion["mejoras"]) or "-")
        filas.append(fila)
    return filas


# Descripción de la función: imprime una tabla con columnas alineadas.
# Parámetros:
#   filas -> lista de listas de str; la primera es el encabezado.
# Resultado: no retorna nada; solo imprime en pantalla.
# Ejemplo: imprimir_tabla([["A", "B"], ["1", "2"]])
def imprimir_tabla(filas):
    anchos = [max(len(fila[i]) for fila in filas) for i in range(len(filas[0]))]
    separador = "-+-".join("-" * ancho for ancho in anchos)
    for numero, fila in enumerate(filas):
        print(" | ".join(texto.ljust(ancho) for texto, ancho in zip(fila, anchos)))
        if numero == 0:
            print(separador)


# Descripción de la función: guarda la tabla en un CSV.
# Parámetros:
#   filas -> lista de listas de str; la primera es el encabezado.
#   ruta  -> archivo CSV que se va a escribir.
# Resultado: no retorna nada; crea o reemplaza el archivo.
# Ejemplo: guardar_tabla(filas, "resultados/tabla_iteraciones.csv")
def guardar_tabla(filas, ruta=ARCHIVO_TABLA):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    # utf-8-sig para que Excel muestre bien ∞, — y las tildes.
    with open(ruta, "w", newline="", encoding="utf-8-sig") as archivo:
        csv.writer(archivo).writerows(filas)


# Descripción de la función: imprime la tabla de iteraciones de una
#   consulta, la ruta reconstruida con los predecesores y el costo; además
#   comprueba que coincida con la función dijkstra de dijkstra.py.
# Parámetros:
#   grafo   -> diccionario de listas de adyacencia.
#   origen  -> vértice de partida (str).
#   destino -> vértice de llegada (str).
# Resultado: lista de filas de la tabla (para guardarla si se desea).
# Ejemplo: mostrar_iteraciones(crear_grafo_original(), "P", "V")
def mostrar_iteraciones(grafo, origen, destino):
    resultado, iteraciones = dijkstra_con_iteraciones(grafo, origen, destino)
    filas = filas_tabla(grafo, iteraciones)

    print(f"Tabla de iteraciones de Dijkstra: {origen} -> {destino}")
    print("Formato de cada celda: distancia (predecesor). "
          "* = se fija en esta iteración, — = ya fijado, ∞ = no alcanzado.")
    print()
    imprimir_tabla(filas)
    print()

    if not resultado["existe_ruta"]:
        print(f"No existe ruta entre {origen} y {destino}.")
        return filas

    # Reconstrucción de la ruta hacia atrás con los predecesores.
    pasos = []
    actual = destino
    while resultado["predecesores"][actual] is not None:
        anterior = resultado["predecesores"][actual]
        pasos.append(f"pred({actual}) = {anterior}")
        actual = anterior
    print("Reconstrucción con predecesores:", ", ".join(pasos))
    print("Ruta:", " -> ".join(resultado["ruta"]))

    # Suma de los pesos de la ruta, arista por arista.
    pesos = []
    for i in range(len(resultado["ruta"]) - 1):
        u, v = resultado["ruta"][i], resultado["ruta"][i + 1]
        pesos.append(next(peso for vecino, peso in grafo[u] if vecino == v))
    print("Costo:", " + ".join(str(p) for p in pesos), "=", resultado["costo"])
    print("Orden de fijación:", ", ".join(resultado["orden_extraccion"]))
    print("Nodos extraídos:", resultado["nodos_extraidos"])
    print("Relajaciones exitosas:", resultado["relajaciones_exitosas"])

    referencia = dijkstra(grafo, origen, destino)
    coincide = (referencia["ruta"] == resultado["ruta"]
                and referencia["costo"] == resultado["costo"]
                and referencia["predecesores"] == resultado["predecesores"])
    print("Coincide con dijkstra() de dijkstra.py:", "sí" if coincide else "NO")
    return filas


if __name__ == "__main__":
    # La consola de Windows puede no usar UTF-8; así se imprimen bien ∞ y —.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    filas = mostrar_iteraciones(crear_grafo_original(), "P", "V")
    guardar_tabla(filas)
    print()
    print("Tabla guardada en:", os.path.normpath(ARCHIVO_TABLA))
