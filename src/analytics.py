"""Análisis de historial personal y estadísticas globales sobre historial_global.csv."""

from collections import Counter

_TABLA_TILDES = str.maketrans("áéíóúüÁÉÍÓÚÜ", "aeiouuAEIOUU")


def normalizar_texto(texto):
    """Pasa a minúsculas, saca tildes y limpia espacios repetidos."""
    sin_tildes = (texto or "").strip().translate(_TABLA_TILDES).lower()
    return " ".join(sin_tildes.split())


def _nombre_mas_usado(variantes):
    return sorted(variantes.items(), key=lambda x: (-x[1], x[0]))[0][0]


def listar_ciudades_usuario(historial, username):
    """Devuelve las ciudades únicas consultadas por un usuario."""
    usuario_obj = username.strip().lower()
    por_clave = {}

    for fila in historial:
        if str(fila.get("NombreDeUsuario", "")).strip().lower() == usuario_obj:
            ciudad = str(fila.get("Ciudad", "")).strip()
            clave = normalizar_texto(ciudad)
            if clave:
                por_clave.setdefault(clave, Counter())[ciudad] += 1

    ciudades = [_nombre_mas_usado(v) for v in por_clave.values()]
    return sorted(ciudades, key=normalizar_texto)


def filtrar_historial_personal(historial, username, ciudad):
    """Filtra consultas por usuario y ciudad y las ordena por fecha."""
    usuario_obj = username.strip().lower()
    ciudad_obj = normalizar_texto(ciudad)
    if not usuario_obj or not ciudad_obj:
        return []

    coincidencias = [
        fila
        for fila in historial
        if str(fila.get("NombreDeUsuario", "")).strip().lower() == usuario_obj
        and normalizar_texto(str(fila.get("Ciudad", ""))) == ciudad_obj
    ]
    return sorted(coincidencias, key=lambda r: str(r.get("Fecha_Hora", "")))


def calcular_estadisticas_globales(historial):
    """Calcula métricas globales, ranking por ciudad, condiciones y serie temporal."""
    if not historial:
        return {
            "total_consultas": 0,
            "usuarios_unicos": 0,
            "ciudades_unicas": 0,
            "ciudades_mas_consultadas": [],
            "max_consultas_ciudad": 0,
            "temperatura_promedio": None,
            "registro_temp_min": None,
            "registro_temp_max": None,
            "humedad_promedio": None,
            "viento_promedio": None,
            "consultas_por_ciudad": [],
            "distribucion_condiciones": [],
            "ciudad_serie_principal": None,
            "serie_temporal_ciudad": [],
        }

    total = len(historial)
    usuarios_unicos = len({str(r["NombreDeUsuario"]).strip().lower() for r in historial})
    variantes_ciudad = {}
    conteo_ciudades = Counter()
    conteo_condiciones = Counter()
    temps, humedades, vientos = [], [], []

    for fila in historial:
        ciudad = str(fila["Ciudad"]).strip()
        clave = normalizar_texto(ciudad)
        variantes_ciudad.setdefault(clave, Counter())[ciudad] += 1
        conteo_ciudades[clave] += 1
        conteo_condiciones[str(fila["Condicion_Clima"]).strip().lower()] += 1
        temps.append(float(fila["Temperatura_C"]))
        humedades.append(float(fila["Humedad_Porcentaje"]))
        vientos.append(float(fila["Viento_kmh"]))

    nombres = {k: _nombre_mas_usado(v) for k, v in variantes_ciudad.items()}

    ranking_ciudades = [
        {
            "ciudad": nombres[clave],
            "clave": clave,
            "consultas": cant,
            "porcentaje": round((cant / total) * 100, 1),
        }
        for clave, cant in sorted(conteo_ciudades.items(), key=lambda x: (-x[1], nombres[x[0]].lower()))
    ]

    max_consultas = ranking_ciudades[0]["consultas"]
    ciudades_top = [c["ciudad"] for c in ranking_ciudades if c["consultas"] == max_consultas]

    distribucion = [
        {
            "condicion": cond,
            "cantidad": cant,
            "porcentaje": round((cant / total) * 100, 1),
        }
        for cond, cant in sorted(conteo_condiciones.items(), key=lambda x: (-x[1], x[0]))
    ]

    reg_min = min(historial, key=lambda r: float(r["Temperatura_C"]))
    reg_max = max(historial, key=lambda r: float(r["Temperatura_C"]))

    clave_top = ranking_ciudades[0]["clave"]
    ciudad_top = ranking_ciudades[0]["ciudad"]
    serie = sorted(
        [
            {
                "fecha_hora": str(r["Fecha_Hora"]),
                "temperatura_c": float(r["Temperatura_C"]),
                "condicion": str(r["Condicion_Clima"]),
                "usuario": str(r["NombreDeUsuario"]),
            }
            for r in historial
            if normalizar_texto(str(r["Ciudad"])) == clave_top
        ],
        key=lambda x: x["fecha_hora"],
    )

    return {
        "total_consultas": total,
        "usuarios_unicos": usuarios_unicos,
        "ciudades_unicas": len(ranking_ciudades),
        "ciudades_mas_consultadas": ciudades_top,
        "max_consultas_ciudad": max_consultas,
        "temperatura_promedio": round(sum(temps) / total, 1),
        "registro_temp_min": {
            "ciudad": reg_min["Ciudad"],
            "temperatura_c": float(reg_min["Temperatura_C"]),
            "fecha_hora": reg_min["Fecha_Hora"],
        },
        "registro_temp_max": {
            "ciudad": reg_max["Ciudad"],
            "temperatura_c": float(reg_max["Temperatura_C"]),
            "fecha_hora": reg_max["Fecha_Hora"],
        },
        "humedad_promedio": round(sum(humedades) / total, 1),
        "viento_promedio": round(sum(vientos) / total, 1),
        "consultas_por_ciudad": ranking_ciudades,
        "distribucion_condiciones": distribucion,
        "ciudad_serie_principal": ciudad_top,
        "serie_temporal_ciudad": serie,
    }


def obtener_serie_temporal_ciudad(historial, ciudad):
    """Obtiene la evolución de temperatura ordenada por fecha para una ciudad."""
    clave_obj = normalizar_texto(ciudad)
    if not clave_obj:
        return None, []

    variantes = Counter()
    serie = []
    for fila in historial:
        ciudad_fila = str(fila.get("Ciudad", "")).strip()
        if normalizar_texto(ciudad_fila) == clave_obj:
            variantes[ciudad_fila] += 1
            serie.append(
                {
                    "fecha_hora": str(fila["Fecha_Hora"]),
                    "temperatura_c": float(fila["Temperatura_C"]),
                    "condicion": str(fila["Condicion_Clima"]),
                    "usuario": str(fila["NombreDeUsuario"]),
                }
            )

    if not serie:
        return None, []

    serie.sort(key=lambda x: x["fecha_hora"])
    return _nombre_mas_usado(variantes), serie
