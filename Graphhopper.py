import requests
from urllib.parse import urlencode

API_KEY = "21c92ce2-4eaa-436f-b868-a63807fa3213"
API_GEOCODE = "https://graphhopper.com/api/1/geocode?"
API_ROUTE = "https://graphhopper.com/api/1/route?"


def obtener_coord(ubicacion):
    """Devuelve latitud, longitud y nombre formateado de una ubicación."""
    
    while not ubicacion.strip():
        ubicacion = input("Ubicación vacía, ingrésela nuevamente: ")

    params = {"q": ubicacion, "limit": 1, "key": API_KEY}
    request_url = API_GEOCODE + urlencode(params)

    respuesta = requests.get(request_url)
    datos = respuesta.json()

    if respuesta.status_code != 200 or len(datos.get("hits", [])) == 0:
        print(f"[❌] Error de Geocoding ({respuesta.status_code}): {datos.get('message', 'Ubicación no encontrada')}")
        return None

    punto = datos["hits"][0]
    latitud = punto["point"]["lat"]
    longitud = punto["point"]["lng"]

    nombre = punto["name"]
    estado = punto.get("state", "")
    pais = punto.get("country", "")

    etiqueta = ", ".join(x for x in [nombre, estado, pais] if x)

    print(f"[✔] Ubicación encontrada: {etiqueta}")
    print(f"URL utilizada: {request_url}\n")

    return latitud, longitud, etiqueta


def solicitar_ruta(origen, destino, modo_transporte):
    """Consulta la API de rutas y muestra distancia e instrucciones."""

    params = {
        "key": API_KEY,
        "locale": "es"
    }

    # Agregar coordenadas
    url = API_ROUTE + urlencode(params) + f"&point={origen[0]},{origen[1]}&point={destino[0]},{destino[1]}"

    respuesta = requests.get(url)
    datos = respuesta.json()

    print("=================================================")
    print(f"URL del routing utilizado:\n{url}")
    print("=================================================")

    if respuesta.status_code != 200:
        print(f"[❌] Error: {datos.get('message', 'No se puede calcular la ruta')}")
        return

    ruta = datos["paths"][0]

    dist_km = ruta["distance"] / 1000
    dist_mi = dist_km / 1.61

    tiempo_ms = ruta["time"]
    horas = int(tiempo_ms / 3600000)
    minutos = int((tiempo_ms % 3600000) / 60000)
    segundos = int((tiempo_ms % 60000) / 1000)

    print(f"Ruta desde: {origen[2]}")
    print(f"Destino: {destino[2]}")
    print(f"Transporte seleccionado: {modo_transporte}")
    print("=================================================")
    print(f"Distancia total: {dist_mi:.2f} millas / {dist_km:.2f} km")
    print(f"Duración estimada: {horas:02}:{minutos:02}:{segundos:02}")
    print("=================================================")

    print("Indicaciones paso a paso:\n")
    for paso in ruta["instructions"]:
        print(f"➡ {paso['text']}  ({paso['distance']/1000:.2f} km)")


def menu():
    modos = {"Auto": "car", "Bicicleta": "bike", "A Pie": "foot"}

    while True:
        print("\n===== MODOS DISPONIBLES =====")
        for modo in modos:
            print(f"- {modo}")
        print("Escriba 'salir' para cerrar el programa")
        print("==============================\n")

        eleccion = input("Seleccione un modo de transporte: ").capitalize()

        if eleccion.lower() in ("salir", "s"):
            break

        tipo = modos.get(eleccion, "car")

        origen = obtener_coord(input("Ubicación de partida: "))
        if not origen:
            continue

        destino = obtener_coord(input("Destino: "))
        if not destino:
            continue

        solicitar_ruta(origen, destino, eleccion)


menu()
