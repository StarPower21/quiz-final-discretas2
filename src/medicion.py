# Integrante1: Dayan Stefany Marulanda Pulido – 202477427
# Integrante2: Schneider Álvarez Gil – 202569328
# Integrante3: Juan Alejandro Marquez – 202559853
#
# Docente: Luis Germán Toro Pareja
# Número de grupo: 51
# Laboratorio 5 (Quiz final)

# Propósito: medir el tiempo de ejecución de las dos versiones de Dijkstra
# (selección lineal y heapq) sobre el grafo original de 8 vértices y sobre
# los grafos generados de 50, 100 y 500 vértices.
#
# Procedimiento para cada grafo:
#   1. El grafo se genera (o se crea) ANTES de tomar cualquier tiempo y el
#      mismo objeto se usa para las dos versiones.
#   2. Prueba inicial: ambas versiones deben encontrar ruta y dar el mismo
#      costo; si no, se detiene la medición.
#   3. Una ejecución de calentamiento de cada versión, sin medir.
#   4. REPETICIONES mediciones de cada versión con time.perf_counter_ns(),
#      alternando lineal y heapq en cada repetición para que ambas sufran
#      por igual cualquier cambio de carga del equipo.
#   5. Dentro del tiempo medido solo está la llamada a Dijkstra: nada de
#      generación, impresión ni gráficas.
#   6. Se calculan mediana, promedio, desviación estándar, mínimo, máximo y
#      coeficiente de variación.
#
# Archivos que produce:
#   resultados/mediciones.csv          -> resumen (una fila por grafo y versión)
#                                         con los datos del equipo.
#   resultados/mediciones_detalle.csv  -> cada repetición individual en ns.
#
# Cómo ejecutar (desde la carpeta raíz del proyecto):
#   python src/medicion.py

import csv
import datetime
import gc
import os
import platform
import statistics
import sys
import time

from dijkstra import dijkstra, dijkstra_heap
from generador import TAMANOS, SEMILLA, calcular_densidad, generar_todos
from grafo import contar_aristas, crear_grafo_original

REPETICIONES = 30               # mediciones por grafo y versión (mínimo 10)
UMBRAL_VARIACION = 10.0         # % de coeficiente de variación considerado alto

CARPETA_RESULTADOS = os.path.join(os.path.dirname(__file__), "..", "resultados")
ARCHIVO_RESUMEN = os.path.join(CARPETA_RESULTADOS, "mediciones.csv")
ARCHIVO_DETALLE = os.path.join(CARPETA_RESULTADOS, "mediciones_detalle.csv")

# Versiones comparadas: (nombre, función, estructura de datos usada).
VERSIONES = [
    ("lineal", dijkstra,
     "listas de adyacencia (dict de listas de tuplas) + selección lineal"),
    ("heapq", dijkstra_heap,
     "listas de adyacencia (dict de listas de tuplas) + montículo binario heapq"),
]


# Descripción de la función: obtiene el nombre comercial del procesador. En
#   Windows se lee del registro; en otros sistemas se usa platform.
# Parámetros: ninguno.
# Resultado: texto con el nombre del procesador.
# Ejemplo: nombre_procesador() -> "Intel(R) Core(TM) i5-1135G7 @ 2.40GHz"
def nombre_procesador():
    if sys.platform == "win32":
        try:
            import winreg
            clave = winreg.OpenKey(
                winreg.HKEY_LOCAL_MACHINE,
                r"HARDWARE\DESCRIPTION\System\CentralProcessor\0")
            nombre, _ = winreg.QueryValueEx(clave, "ProcessorNameString")
            winreg.CloseKey(clave)
            return nombre.strip()
        except OSError:
            pass
    elif sys.platform.startswith("linux"):
        try:
            with open("/proc/cpuinfo", encoding="utf-8") as archivo:
                for linea in archivo:
                    if linea.startswith("model name"):
                        return linea.split(":", 1)[1].strip()
        except OSError:
            pass
    return platform.processor() or platform.machine()


# Descripción de la función: obtiene la memoria RAM total del equipo en GB.
# Parámetros: ninguno.
# Resultado: número de GB redondeado a 1 decimal, o None si no se puede leer.
# Ejemplo: memoria_ram_gb() -> 15.7
def memoria_ram_gb():
    try:
        if sys.platform == "win32":
            import ctypes

            # Estructura MEMORYSTATUSEX de la API de Windows.
            class EstadoMemoria(ctypes.Structure):
                _fields_ = [
                    ("dwLength", ctypes.c_ulong),
                    ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong),
                    ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong),
                    ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong),
                    ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
                ]

            estado = EstadoMemoria()
            estado.dwLength = ctypes.sizeof(EstadoMemoria)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(estado))
            total = estado.ullTotalPhys
        else:
            total = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES")
        return round(total / 1024 ** 3, 1)
    except (AttributeError, OSError, ValueError):
        return None


# Descripción de la función: reúne los datos del equipo donde se mide.
# Parámetros: ninguno.
# Resultado: diccionario con procesador, núcleos lógicos, RAM, sistema
#   operativo y versión de Python.
# Ejemplo: datos_equipo()["python"] -> "CPython 3.14.0"
def datos_equipo():
    return {
        "procesador": nombre_procesador(),
        "nucleos_logicos": os.cpu_count(),
        "ram_gb": memoria_ram_gb(),
        "sistema_operativo": platform.platform(),
        "python": f"{platform.python_implementation()} {platform.python_version()}",
    }


# Descripción de la función: busca el vértice más lejano al origen, para que
#   cada medición obligue a Dijkstra a recorrer todo el grafo. Se hace sobre
#   una copia con un vértice auxiliar aislado: como es inalcanzable, Dijkstra
#   fija todos los demás vértices y el último fijado es el más lejano.
# Parámetros:
#   grafo  -> diccionario de listas de adyacencia (no se modifica).
#   origen -> vértice de partida (str).
# Resultado: nombre del vértice con mayor distancia mínima desde el origen.
# Ejemplo: vertice_mas_lejano(crear_grafo_original(), "P") -> "V"
def vertice_mas_lejano(grafo, origen):
    copia = dict(grafo)
    auxiliar = "__auxiliar__"
    copia[auxiliar] = []
    resultado = dijkstra_heap(copia, origen, auxiliar)
    return resultado["orden_extraccion"][-1]


# Descripción de la función: mide UNA ejecución de Dijkstra en nanosegundos.
#   El recolector de basura se apaga durante la llamada para que una
#   recolección no caiga al azar dentro de una sola medición.
# Parámetros:
#   algoritmo -> función dijkstra o dijkstra_heap.
#   grafo, origen, destino -> argumentos de la consulta.
# Resultado: tiempo transcurrido en nanosegundos (int).
# Ejemplo: medir_una_vez(dijkstra, g, "P", "V") -> 18400
def medir_una_vez(algoritmo, grafo, origen, destino):
    gc_activo = gc.isenabled()
    gc.disable()
    try:
        inicio = time.perf_counter_ns()
        algoritmo(grafo, origen, destino)
        fin = time.perf_counter_ns()
    finally:
        if gc_activo:
            gc.enable()
    return fin - inicio


# Descripción de la función: comprueba que las dos versiones funcionan sobre
#   el grafo antes de medir: deben encontrar ruta y dar el mismo costo.
# Parámetros:
#   grafo, origen, destino -> consulta que se va a medir.
# Resultado: diccionario devuelto por dijkstra_heap (ruta, costo, ...).
#   Lanza RuntimeError si las versiones no coinciden o no hay ruta.
# Ejemplo: prueba_inicial(crear_grafo_original(), "P", "V")["costo"] -> 1310
def prueba_inicial(grafo, origen, destino):
    lineal = dijkstra(grafo, origen, destino)
    con_heap = dijkstra_heap(grafo, origen, destino)
    if not lineal["existe_ruta"] or not con_heap["existe_ruta"]:
        raise RuntimeError(f"No se encontró ruta {origen} -> {destino}.")
    if lineal["costo"] != con_heap["costo"]:
        raise RuntimeError(
            f"Las versiones no coinciden en {origen} -> {destino}: "
            f"lineal = {lineal['costo']}, heapq = {con_heap['costo']}.")
    return con_heap


# Descripción de la función: calcula las estadísticas de una lista de
#   tiempos en nanosegundos y las devuelve en milisegundos.
# Parámetros:
#   tiempos_ns -> lista de tiempos (int) en nanosegundos.
# Resultado: diccionario con mediana, promedio, desviación, mínimo, máximo
#   (en ms), coeficiente de variación (%) y si la variación es importante.
# Ejemplo: resumir([1000000, 1200000, 1100000])
#          -> {"mediana_ms": 1.1, "promedio_ms": 1.1, ...}
def resumir(tiempos_ns):
    a_ms = 1 / 1_000_000
    promedio = statistics.mean(tiempos_ns)
    desviacion = statistics.stdev(tiempos_ns) if len(tiempos_ns) > 1 else 0.0
    coef_variacion = 100 * desviacion / promedio if promedio else 0.0
    return {
        "mediana_ms": statistics.median(tiempos_ns) * a_ms,
        "promedio_ms": promedio * a_ms,
        "desviacion_ms": desviacion * a_ms,
        "minimo_ms": min(tiempos_ns) * a_ms,
        "maximo_ms": max(tiempos_ns) * a_ms,
        "coef_variacion_pct": coef_variacion,
        "variacion_importante": "sí" if coef_variacion > UMBRAL_VARIACION else "no",
    }


# Descripción de la función: arma la lista de pruebas: el grafo original
#   (P -> V) y los grafos generados (N1 -> vértice más lejano). Todo se
#   construye aquí, antes de cualquier medición.
# Parámetros: ninguno.
# Resultado: lista de tuplas (numero_prueba, grafo, origen, destino).
# Ejemplo: preparar_pruebas()[0] -> (1, {grafo original}, "P", "V")
def preparar_pruebas():
    pruebas = [(1, crear_grafo_original(), "P", "V")]
    grafos = generar_todos()
    for numero, n in enumerate(TAMANOS, start=2):
        grafo = grafos[n]
        pruebas.append((numero, grafo, "N1", vertice_mas_lejano(grafo, "N1")))
    return pruebas


# Descripción de la función: ejecuta todo el procedimiento de medición y
#   guarda los dos CSV.
# Parámetros:
#   repeticiones -> mediciones por grafo y versión (debe ser >= 10).
# Resultado: lista de filas del resumen (diccionarios).
# Ejemplo: medir_todo(30) -> [{"prueba": 1, "vertices": 8, ...}, ...]
def medir_todo(repeticiones=REPETICIONES):
    if repeticiones < 10:
        raise ValueError("Se necesitan al menos 10 repeticiones.")

    equipo = datos_equipo()
    fecha = datetime.datetime.now().isoformat(timespec="seconds")
    pruebas = preparar_pruebas()

    filas_resumen = []
    filas_detalle = []

    for numero, grafo, origen, destino in pruebas:
        referencia = prueba_inicial(grafo, origen, destino)
        vertices = len(grafo)
        aristas = contar_aristas(grafo)
        densidad = calcular_densidad(grafo)
        print(f"Prueba {numero}: |V| = {vertices}, |E| = {aristas}, "
              f"{origen} -> {destino}, costo = {referencia['costo']}")

        # Calentamiento: una ejecución de cada versión que no se registra.
        for _, algoritmo, _ in VERSIONES:
            algoritmo(grafo, origen, destino)

        tiempos = {nombre: [] for nombre, _, _ in VERSIONES}
        for repeticion in range(1, repeticiones + 1):
            for nombre, algoritmo, _ in VERSIONES:
                t = medir_una_vez(algoritmo, grafo, origen, destino)
                tiempos[nombre].append(t)
                filas_detalle.append({
                    "prueba": numero,
                    "vertices": vertices,
                    "algoritmo": nombre,
                    "repeticion": repeticion,
                    "tiempo_ns": t,
                })

        for nombre, _, estructura in VERSIONES:
            estadisticas = resumir(tiempos[nombre])
            fila = {
                "prueba": numero,
                "vertices": vertices,
                "aristas": aristas,
                "densidad": round(densidad, 6),
                "origen": origen,
                "destino": destino,
                "costo": referencia["costo"],
                "nodos_extraidos": referencia["nodos_extraidos"],
                "algoritmo": nombre,
                "estructura_datos": estructura,
                "repeticiones": repeticiones,
            }
            for clave, valor in estadisticas.items():
                fila[clave] = round(valor, 6) if isinstance(valor, float) else valor
            fila["semilla"] = SEMILLA if numero > 1 else ""
            fila.update(equipo)
            fila["fecha"] = fecha
            filas_resumen.append(fila)
            print(f"   {nombre:<6}  mediana = {estadisticas['mediana_ms']:.4f} ms  "
                  f"promedio = {estadisticas['promedio_ms']:.4f} ms  "
                  f"CV = {estadisticas['coef_variacion_pct']:.1f} %  "
                  f"variación importante: {estadisticas['variacion_importante']}")

    guardar_csv(filas_resumen, ARCHIVO_RESUMEN)
    guardar_csv(filas_detalle, ARCHIVO_DETALLE)
    return filas_resumen


# Descripción de la función: escribe una lista de diccionarios en un CSV,
#   usando las claves del primero como encabezado.
# Parámetros:
#   filas -> lista de diccionarios con las mismas claves.
#   ruta  -> archivo CSV que se va a escribir.
# Resultado: no retorna nada; crea o reemplaza el archivo.
# Ejemplo: guardar_csv([{"a": 1}], "resultados/x.csv")
def guardar_csv(filas, ruta):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    # utf-8-sig para que Excel muestre bien las tildes al abrir el archivo.
    with open(ruta, "w", newline="", encoding="utf-8-sig") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=list(filas[0].keys()))
        escritor.writeheader()
        escritor.writerows(filas)


if __name__ == "__main__":
    equipo = datos_equipo()
    print("Equipo de medición:")
    for clave, valor in equipo.items():
        print(f"   {clave}: {valor}")
    print()
    medir_todo()
    print()
    print("Resumen guardado en:", os.path.normpath(ARCHIVO_RESUMEN))
    print("Detalle guardado en:", os.path.normpath(ARCHIVO_DETALLE))
