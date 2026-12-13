# Integrante1: Dayan Stefany Marulanda Pulido – 202477427
# Integrante2: Schneider Álvarez Gil – 202569328
# Integrante3: Juan Alejandro Marquez – 202559853
#
# Docente: Luis Germán Toro Pareja
# Número de grupo:
# Laboratorio 5 (Quiz final)

# Propósito: prueba de consistencia del agente. Ejecuta varias consultas
# (con cambios controlados de peso), compara la ruta y el costo calculados
# por Dijkstra con la respuesta del agente y calcula la precisión (%).

import csv
import sys

from agente import (ejecutar_dijkstra,
                    resumen_para_modelo, responder_consulta, ollama_activo)
from grafo import crear_grafo_original, cambiar_peso

# Cada caso: (origen, destino, cambios de peso)
CASOS = [
    ("P", "V", []),
    ("V", "P", []),
    ("A", "E", []),
    ("C", "V", []),
    ("B", "F", []),
    ("P", "C", []),
    ("D", "V", []),
    ("A", "V", []),
    ("P", "E", []),
    ("P", "V", [("D", "F", 500)]),
    ("C", "V", [("D", "F", 500)]),
    ("P", "V", [("D", "F", 500), ("B", "D", 100)]),
    ("E", "V", [("E", "V", 1000)]),
]

# Descripción de la función: crea el grafo original y le aplica los cambios
#   de peso, dados como lista de tuplas (u, v, peso).
# Parámetros:
#   cambios -> lista de tuplas (u, v, peso); vacía si no hay cambios.
# Resultado: diccionario de listas de adyacencia con los pesos cambiados.
# Ejemplo: armar_grafo([("D", "F", 500)]) -> grafo donde D-F pesa 500
def armar_grafo(cambios):
    g = crear_grafo_original()
    for u, v, peso in cambios:
        cambiar_peso(g, u, v, peso)
    return g

# Descripción de la función: indica si la respuesta del agente contiene la
#   ruta y el costo que calculó Python.
# Parámetros:
#   respuesta -> texto del agente (str o None).
#   resultado -> diccionario devuelto por dijkstra.
# Resultado: True si contiene ambos, False si no.
# Ejemplo: es_correcta("P -> B con costo 740", r) -> True/False
def es_correcta(respuesta, resultado):
    if respuesta is None:
        return False
    ruta = " -> ".join(resultado["ruta"])
    costo = str(resultado["costo"])

    # Separar la respuesta en "palabras" quitando signos de puntuación
    numeros = [p.strip("¿?¡!.,;:()[]") for p in respuesta.split()]

    return ruta in respuesta and costo in numeros

# Descripción de la función: ejecuta todos los casos de CASOS, compara la
#   respuesta del agente con el resultado de Dijkstra, guarda la tabla en
#   consistencia_agente.csv e imprime la precisión (%).
# Parámetros: ninguno.
# Resultado: no retorna nada; escribe el CSV e imprime por consola.
# Ejemplo: main() -> "Precisión (%) = 100.0"
def main():
    if not ollama_activo():
        print("Ollama no está disponible. Ejecute 'ollama serve' y reintente.")
        sys.exit()

    # Ciclo principal: una vuelta por caso.
    filas = []
    correctas = 0

    for numero, (origen, destino, cambios) in enumerate(CASOS, start=1):
        g = armar_grafo(cambios)                              
        resultado = ejecutar_dijkstra(g, origen, destino)     
        resumen = resumen_para_modelo(resultado, origen, destino, 0.0)
        pregunta = f"Ruta de menor costo entre {origen} y {destino}"
        respuesta = responder_consulta(pregunta, resumen)
        correcta = es_correcta(respuesta, resultado)            

        if respuesta is None:
            print(f"Consulta {numero}: Ollama no respondió. Se cancela la prueba.")
            sys.exit()
        if correcta:
            correctas += 1
            estado = "correcto"
        else:
            estado = "incorrecto"

        print(numero, origen, destino, estado)

        texto_cambios = ", ".join(f"{u}-{v}={peso}" for u, v, peso in cambios) or "ninguno"

        filas.append([numero, origen, destino, texto_cambios,
                    " -> ".join(resultado["ruta"]), resultado["costo"],
                    (respuesta or "").replace("\n", " "), estado])

    # Guardar la tabla
    with open("consistencia_agente.csv", "w", newline="",
            encoding="utf-8-sig") as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow(["consulta", "origen", "destino", "cambios_de_peso",
                        "ruta_python", "costo_python", "respuesta_agente",
                        "resultado"])
        escritor.writerows(filas)
        escritor.writerow([])
        escritor.writerow(["Precisión (%)", correctas / len(CASOS) * 100])

    # Descripción de la función: ejecuta todos los casos de CASOS, compara la
    #   respuesta del agente con el resultado de Dijkstra, guarda la tabla en
    #   resultados/consistencia_agente.csv e imprime la precisión (%).
    # Parámetros: ninguno.
    # Resultado: no retorna nada; escribe el CSV e imprime por consola.
    # Ejemplo: main() -> "Precisión (%) = 100.0"
    def main():
        print("hola")

    print("Precisión (%) =", correctas / len(CASOS) * 100)

if __name__ == "__main__":
    print("hello")