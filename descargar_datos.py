import json
import os
import urllib.parse
import urllib.request

LAT_MIN, LAT_MAX = 35.90, 37.50
LON_MIN, LON_MAX = -7.05, -5.10

URL_MDT = "https://servicios.idee.es/wcs-inspire/mdt"
URL_OSM = "https://overpass-api.de/api/interpreter"
CABECERA = {"User-Agent": "simulador-radar-atc-estudiante/1.0"}

os.makedirs("datos", exist_ok=True)


def descargar(url, datos=None):
    peticion = urllib.request.Request(url, data=datos, headers=CABECERA)
    with urllib.request.urlopen(peticion, timeout=300) as respuesta:
        return respuesta.read()


def descargar_mdt():
    """Descarga el modelo digital del terreno de 200 m del IGN en formato ArcGrid."""
    for eje_x, eje_y in (("x", "y"), ("Long", "Lat"), ("lon", "lat")):
        parametros = (
            "request=GetCoverage&service=WCS&version=2.0.1"
            "&coverageid=Elevacion4258_200&interpolationMethod=bilinear"
            "&crs=EPSG:4258&format=ArcGrid"
            f"&subset={eje_x}({LON_MIN},{LON_MAX})&subset={eje_y}({LAT_MIN},{LAT_MAX})"
        )
        try:
            contenido = descargar(URL_MDT + "?" + parametros)
        except Exception as error:
            print("Fallo con los ejes", eje_x, eje_y, "->", error)
            continue
        inicio = contenido.lower().find(b"ncols")
        if inicio != -1:
            contenido = contenido[inicio:]
            fin = contenido.rfind(b"\r\n--wcs")
            if fin != -1:
                contenido = contenido[:fin]
            with open("datos/mdt200.asc", "wb") as archivo:
                archivo.write(contenido)
            print("Terreno guardado en datos/mdt200.asc,", len(contenido) // 1024, "KB")
            return True
        print("Respuesta inesperada con los ejes", eje_x, eje_y)
        print(contenido[:300])
    return False


def descargar_osm():
    """Descarga costa, rios, carreteras, ciudades y el plano del aeropuerto de OpenStreetMap."""
    caja = f"{LAT_MIN},{LON_MIN},{LAT_MAX},{LON_MAX}"
    caja_aeropuerto = "36.70,-6.12,36.80,-6.00"
    consulta = f"""
    [out:json][timeout:180];
    (
      way["natural"="coastline"]({caja});
      way["waterway"="river"]({caja});
      way["highway"~"^(motorway|trunk|primary)$"]({caja});
      node["place"~"^(city|town)$"]({caja});
      way["aeroway"~"^(runway|taxiway|apron|terminal|helipad)$"]({caja_aeropuerto});
    );
    out geom;
    """
    datos = urllib.parse.urlencode({"data": consulta}).encode()
    try:
        contenido = descargar(URL_OSM, datos)
    except Exception as error:
        print("Fallo al pedir los datos de OpenStreetMap ->", error)
        return False
    try:
        resultado = json.loads(contenido)
    except ValueError:
        print("Respuesta inesperada de OpenStreetMap")
        print(contenido[:300])
        return False
    with open("datos/osm.json", "w", encoding="utf-8") as archivo:
        json.dump(resultado, archivo)
    print("OpenStreetMap guardado en datos/osm.json,", len(resultado["elements"]), "elementos")
    return True


if __name__ == "__main__":
    bien_mdt = descargar_mdt()
    bien_osm = descargar_osm()
    print("Terreno", "correcto" if bien_mdt else "FALLÓ", "y OpenStreetMap", "correcto" if bien_osm else "FALLÓ")