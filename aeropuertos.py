import math


def aip_a_grados(txt):
    """'365118.9N' o '0054726.4W' -> grados decimales (negativo para S y W)."""
    hemi = txt[-1]
    num = txt[:-1]
    ent, _, dec = num.partition(".")
    gr_dig = 2 if hemi in "NS" else 3
    g = int(ent[:gr_dig]); m = int(ent[gr_dig:gr_dig + 2]); s = float(ent[gr_dig + 2:] + ("." + dec if dec else ""))
    v = g + m / 60 + s / 3600
    return -v if hemi in "SW" else v


def _pt(lat, lon, desc="", elev_ft=None):
    return {"lat": aip_a_grados(lat), "lon": aip_a_grados(lon), "desc": desc, "elev_ft": elev_ft}


LEJR = {
    "nombre": "Jerez",
    "elev_ft": 93,
    "declinacion_mag_deg": -1.0,           # 1 grado W (AIP 2020): verdadero = magnetico - 1
    "altitud_transicion_ft": 6000,
    "pistas": {
        "20": {"rumbo_geo": 201.43, "rumbo_mag": 202, "longitud_m": 2300,
               "umbral": _pt("364515.37N", "0060319.46W", "Umbral RWY 20", 93)},
        "02": {"rumbo_geo": 21.43, "rumbo_mag": 22, "longitud_m": 2300,
               "umbral": _pt("364405.91N", "0060353.33W", "Umbral RWY 02", 68)},
    },
    "fijos": {
        "HIJ":   _pt("383029N",   "0050559W",   "VOR/DME HINOJOSA 114.70"),
        "SVL":   _pt("372539N",   "0054544W",   "DVOR/DME SEVILLA 113.70"),
        "XETAN": _pt("370104.1N", "0055546.3W", "IAF, R-022 JRZ / 13.0 DME"),
        "JRZ":   _pt("364854.9N", "0060134.7W", "IAF, DVOR/DME JEREZ 113.00", 295),
        "ARSAS": _pt("365118.9N", "0054726.4W", "IAF, espera de la frustrada"),
    },
    # Solo existen procedimientos convencionales publicados para la RWY 20.
    # En la RWY 02 el AIP publica solo aproximaciones RNP, que no se han estudiado.
    "llegada_star": {                      # STAR 2 HIJ2U (rwy 20), minimos de altitud y IAS max (cat. C)
        "HIJ":   {"alt_min_ft": 10000},
        "SVL":   {"alt_min_ft": 10000},
        "XETAN": {"alt_min_ft": 5000, "alt_max_ft": 5000, "ias_max_kt": 250},
        "JRZ":   {"alt_min_ft": 3000, "ias_max_kt": 210},
    },
    "circuito_jrz": {"alejamiento_radial": 22, "dme_alejamiento_nm": 8.0, "sentido": "derecha",
                      "ias_kt": 210, "alt_ft": 3000},
    "ils_z_20": {
        "IF":  _pt("365530.4N", "0055818.7W", "IF, 11.0 DME ILS"),
        "FAP": _pt("365035.8N", "0060042.9W", "FAP, 5.73 DME ILS"),
        "curso_geo": 201.43, "senda_deg": 3.00, "rdh_ft": 52,
        "alt_if_ft": 3000, "alt_fap_ft": 2000, "ias_if_kt": 180, "ias_fap_kt": 160,
        # OCA/H CAT I por categoria (IAC 4): (OCA ft, OCH ft)
        "minimos": {"A": (317, 224), "B": (329, 236), "C": (337, 244), "D": (348, 255)},
    },
    "vor_20": {
        "IF":   _pt("365527.7N", "0055827.6W", "IF, 7.0 DME JRZ"),
        "FAF":  _pt("365000.7N", "0060103.9W", "FAF, 1.2 DME JRZ"),
        "MAPT": _pt("364606.8N", "0060255.6W", "MAPt, 3.0 DME JRZ R-202"),
        "alt_if_ft": 3000, "alt_faf_ft": 1700, "pendiente_final_pct": 5.2,
        "ias_if_kt": 180, "ias_faf_kt": 160,
        # OCA/H (IAC 8): 630 (540) para las cuatro categorias
        "minimos": {"A": (630, 540), "B": (630, 540), "C": (630, 540), "D": (630, 540)},
    },
    "frustrada": {                         # comun a ILS Z y VOR (IAC 4 e IAC 8)
        "rumbo_inicial": "rumbo de pista",
        "dme_viraje_nm": 9.5, "arco_dme_nm": 11.5,
        "radial_cruce": 146, "alt_cruce_ft": 3000, "radial_fin": 89,
        "viraje_al_arco": "izquierda", "alt_espera_ft": 5000,
        "gradiente_min_pct": {"ILS": 3.8, "VOR": 3.2},     # hasta 3000 ft
        "gradiente_3000_5000_pct": 2.5,                     # nominal PANS-OPS (trabajo TNyCA)
        "ias_kt": {"recto": 160, "viraje_arco": 240, "espera": 210},   # cat. C (trabajo TNyCA)
    },
    "espera_arsas": {
        "rumbo_acercamiento_mag": 259, "sentido": "izquierda",
        "alejamiento_hasta_dme_jrz_nm": 17.0,
        "alt_min_ft": 5000, "ias_max_kt": 210,
    },
}

# ---------------------------------------------------------------------------
# VALORES DE JUEGO (no salen del AIP). Cada uno se explicara en el manual.
JUEGO = {
    "separacion_espera_ft": 1000,   # niveles de espera ARSAS: 5000, 6000, ... (el AIP solo da el minimo 5000)
    "umbral_capturar_loc_deg": 45,  # angulo maximo de interceptacion para capturar el localizador
}

if __name__ == "__main__":
    f = LEJR["fijos"]["XETAN"]; t = LEJR["pistas"]["20"]["umbral"]; a = LEJR["fijos"]["ARSAS"]
    print(round(f["lat"], 4), round(f["lon"], 4))   # esperado 37.0178 -5.9295
    print(round(t["lat"], 4), round(t["lon"], 4))   # esperado 36.7543 -6.0554
    print(round(a["lat"], 4), round(a["lon"], 4))   # esperado 36.8552 -5.7907
