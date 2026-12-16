# Integrante1: Dayan Stefany Marulanda Pulido – 202477427
# Integrante2: Schneider Álvarez Gil – 202569328
# Integrante3: Juan Alejandro Marquez – 202559853
#
# Docente: Luis Germán Toro Pareja
# Número de grupo: 51
# Laboratorio 5 (Quiz final)

# Propósito: generar las gráficas de tiempo vs. número de vértices a partir
# del CSV de resumen que produce medicion.py.
#
# Gráficas que se guardan en resultados/graficas/:
#   tiempo_vs_nodos.png      -> mediana y promedio (dos paneles), escala lineal.
#   tiempo_vs_nodos_log.png  -> mediana en escala log-log, donde la pendiente
#                               de cada línea refleja el orden de crecimiento.
#
# Cómo ejecutar (desde la carpeta raíz del proyecto, después de medicion.py):
#   python src/graficas.py

import csv
import os

import matplotlib
matplotlib.use("Agg")           # solo se guardan imágenes, no se abre ventana
import matplotlib.pyplot as plt

CARPETA_RESULTADOS = os.path.join(os.path.dirname(__file__), "..", "resultados")
ARCHIVO_RESUMEN = os.path.join(CARPETA_RESULTADOS, "mediciones.csv")
CARPETA_GRAFICAS = os.path.join(CARPETA_RESULTADOS, "graficas")

# Color y nombre visible de cada versión; siempre los mismos en todas las
# gráficas para que cada versión se reconozca igual.
ESTILOS = {
    "lineal": {"color": "#257de0", "etiqueta": "Selección lineal  O(V² + E)"},
    "heapq": {"color": "#f47230", "etiqueta": "Cola de prioridad heapq  O((V + E) log V)"},
}
COLOR_TEXTO = "#333333"
COLOR_GUIAS = "#d9d9d9"


# Descripción de la función: lee el CSV de resumen y agrupa los datos por
#   versión del algoritmo, ordenados por número de vértices.
# Parámetros:
#   ruta -> archivo CSV generado por medicion.py.
# Resultado: diccionario {algoritmo: {"vertices": [...], "mediana_ms": [...],
#   "promedio_ms": [...], "minimo_ms": [...], "maximo_ms": [...]}}.
# Ejemplo: leer_resumen(ARCHIVO_RESUMEN)["heapq"]["vertices"] -> [8, 50, 100, 500]
def leer_resumen(ruta=ARCHIVO_RESUMEN):
    if not os.path.exists(ruta):
        raise FileNotFoundError(
            f"No existe {os.path.normpath(ruta)}. Ejecute primero src/medicion.py.")

    filas = []
    with open(ruta, newline="", encoding="utf-8-sig") as archivo:
        for fila in csv.DictReader(archivo):
            filas.append(fila)
    filas.sort(key=lambda f: int(f["vertices"]))

    datos = {}
    for fila in filas:
        serie = datos.setdefault(fila["algoritmo"], {
            "vertices": [], "mediana_ms": [], "promedio_ms": [],
            "minimo_ms": [], "maximo_ms": [],
        })
        serie["vertices"].append(int(fila["vertices"]))
        for clave in ("mediana_ms", "promedio_ms", "minimo_ms", "maximo_ms"):
            serie[clave].append(float(fila[clave]))
    return datos


# Descripción de la función: aplica el estilo común a un panel: cuadrícula
#   suave, sin bordes superior/derecho y textos en gris oscuro.
# Parámetros:
#   eje -> objeto Axes de matplotlib.
# Resultado: no retorna nada; modifica el panel.
# Ejemplo: dar_estilo(eje)
def dar_estilo(eje):
    eje.grid(True, color=COLOR_GUIAS, linewidth=0.8)
    eje.set_axisbelow(True)
    for lado in ("top", "right"):
        eje.spines[lado].set_visible(False)
    for lado in ("left", "bottom"):
        eje.spines[lado].set_color(COLOR_GUIAS)
    eje.tick_params(colors=COLOR_TEXTO)
    eje.xaxis.label.set_color(COLOR_TEXTO)
    eje.yaxis.label.set_color(COLOR_TEXTO)
    eje.title.set_color(COLOR_TEXTO)


# Descripción de la función: dibuja en un panel una línea por versión con
#   la estadística indicada, y escribe el valor del último punto (el grafo
#   más grande) al final de cada línea.
# Parámetros:
#   eje         -> objeto Axes de matplotlib.
#   datos       -> diccionario devuelto por leer_resumen.
#   estadistica -> "mediana_ms" o "promedio_ms".
# Resultado: no retorna nada; dibuja sobre el panel.
# Ejemplo: dibujar_series(eje, datos, "mediana_ms")
def dibujar_series(eje, datos, estadistica):
    for algoritmo, estilo in ESTILOS.items():
        if algoritmo not in datos:
            continue
        serie = datos[algoritmo]
        eje.plot(serie["vertices"], serie[estadistica], color=estilo["color"],
                 linewidth=2, marker="o", markersize=7,
                 markeredgecolor="white", markeredgewidth=1.5,
                 label=estilo["etiqueta"])
        eje.annotate(f"{serie[estadistica][-1]:.2f} ms",
                     xy=(serie["vertices"][-1], serie[estadistica][-1]),
                     xytext=(8, 0), textcoords="offset points",
                     va="center", fontsize=9, color=COLOR_TEXTO)


# Descripción de la función: gráfica principal con dos paneles (mediana y
#   promedio) en escala lineal y el mismo eje Y para poder compararlos.
# Parámetros:
#   datos -> diccionario devuelto por leer_resumen.
#   ruta  -> archivo PNG que se va a escribir.
# Resultado: no retorna nada; guarda la imagen.
# Ejemplo: grafica_lineal(datos, "resultados/graficas/tiempo_vs_nodos.png")
def grafica_lineal(datos, ruta):
    figura, ejes = plt.subplots(1, 2, figsize=(12, 5), sharey=True)
    for eje, estadistica, titulo in (
            (ejes[0], "mediana_ms", "Mediana"),
            (ejes[1], "promedio_ms", "Promedio")):
        dibujar_series(eje, datos, estadistica)
        dar_estilo(eje)
        eje.set_title(titulo, loc="left", fontsize=12)
        eje.set_xlabel("Número de vértices |V|")
        eje.set_xticks(datos[next(iter(datos))]["vertices"])
        eje.margins(x=0.12)
    ejes[0].set_ylabel("Tiempo de Dijkstra (ms)")
    manejadores, etiquetas = ejes[0].get_legend_handles_labels()
    figura.legend(manejadores, etiquetas, loc="upper center", ncol=2,
                  frameon=False, fontsize=10, bbox_to_anchor=(0.5, 0.94))
    figura.suptitle("Tiempo de ejecución de Dijkstra vs. número de vértices",
                    x=0.02, ha="left", fontsize=14, color=COLOR_TEXTO)
    figura.tight_layout(rect=(0, 0, 1, 0.93))
    figura.savefig(ruta, dpi=150)
    plt.close(figura)


# Descripción de la función: gráfica de la mediana en escala log-log. En
#   esta escala una función n^k se ve como una recta de pendiente k, así que
#   se puede comparar el crecimiento real con la complejidad teórica.
#   Las barras verticales muestran el rango entre el mínimo y el máximo.
# Parámetros:
#   datos -> diccionario devuelto por leer_resumen.
#   ruta  -> archivo PNG que se va a escribir.
# Resultado: no retorna nada; guarda la imagen.
# Ejemplo: grafica_log(datos, "resultados/graficas/tiempo_vs_nodos_log.png")
def grafica_log(datos, ruta):
    figura, eje = plt.subplots(figsize=(8, 5.5))
    for algoritmo, estilo in ESTILOS.items():
        if algoritmo not in datos:
            continue
        serie = datos[algoritmo]
        abajo = [m - mn for m, mn in zip(serie["mediana_ms"], serie["minimo_ms"])]
        arriba = [mx - m for m, mx in zip(serie["mediana_ms"], serie["maximo_ms"])]
        eje.errorbar(serie["vertices"], serie["mediana_ms"], yerr=[abajo, arriba],
                     color=estilo["color"], linewidth=2, marker="o", markersize=7,
                     markeredgecolor="white", markeredgewidth=1.5,
                     elinewidth=1, capsize=3, label=estilo["etiqueta"])
    eje.set_xscale("log")
    eje.set_yscale("log")
    vertices = datos[next(iter(datos))]["vertices"]
    eje.set_xticks(vertices)
    eje.set_xticklabels([str(v) for v in vertices])
    eje.minorticks_off()
    dar_estilo(eje)
    eje.set_xlabel("Número de vértices |V| (escala logarítmica)")
    eje.set_ylabel("Mediana del tiempo (ms, escala logarítmica)")
    eje.set_title("Mediana del tiempo vs. número de vértices (log-log)\n"
                  "barras: rango entre mínimo y máximo",
                  loc="left", fontsize=12)
    eje.legend(frameon=False, fontsize=10, loc="upper left")
    figura.tight_layout()
    figura.savefig(ruta, dpi=150)
    plt.close(figura)


# Descripción de la función: genera todas las gráficas a partir del CSV.
# Parámetros:
#   ruta_csv -> archivo de resumen generado por medicion.py.
# Resultado: lista con las rutas de las imágenes generadas.
# Ejemplo: generar_graficas() -> [".../tiempo_vs_nodos.png", ...]
def generar_graficas(ruta_csv=ARCHIVO_RESUMEN):
    datos = leer_resumen(ruta_csv)
    os.makedirs(CARPETA_GRAFICAS, exist_ok=True)
    ruta_lineal = os.path.join(CARPETA_GRAFICAS, "tiempo_vs_nodos.png")
    ruta_log = os.path.join(CARPETA_GRAFICAS, "tiempo_vs_nodos_log.png")
    grafica_lineal(datos, ruta_lineal)
    grafica_log(datos, ruta_log)
    return [ruta_lineal, ruta_log]


if __name__ == "__main__":
    for ruta in generar_graficas():
        print("Gráfica guardada en:", os.path.normpath(ruta))
