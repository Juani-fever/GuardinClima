"""Consultas de clima actual usando la API de OpenWeatherMap."""

from datetime import datetime

import requests

from src.config import HTTP_TIMEOUT_SEGUNDOS, OPENWEATHER_BASE_URL, obtener_openweather_api_key
from src.security import ocultar_api_key


def obtener_clima_actual(ciudad, api_key=None):
    """Obtiene el clima actual de una ciudad. Retorna (datos, None) o (None, error)."""
    ciudad_limpia = (ciudad or "").strip()
    if not ciudad_limpia:
        return None, "Tenés que ingresar el nombre de una ciudad."

    clave = api_key if api_key is not None else obtener_openweather_api_key()
    if not clave:
        return (
            None,
            "Falta configurar OPENWEATHER_API_KEY en el archivo .env.",
        )

    parametros = {
        "q": ciudad_limpia,
        "appid": clave,
        "units": "metric",
        "lang": "es",
    }

    respuesta = None
    try:
        respuesta = requests.get(
            OPENWEATHER_BASE_URL,
            params=parametros,
            timeout=HTTP_TIMEOUT_SEGUNDOS,
        )
        respuesta.raise_for_status()
        datos_json = respuesta.json()
    except requests.exceptions.HTTPError as err_http:
        codigo = respuesta.status_code if respuesta is not None else None
        if codigo == 401:
            return (
                None,
                "Error 401 de OpenWeatherMap: API key inválida o todavía no activada "
                "(una key nueva puede tardar hasta 2 horas en activarse).",
            )
        if codigo == 404:
            return (
                None,
                f"No se encontró la ciudad '{ciudad_limpia}'. Probá escribirla bien o sumar el país (ej. 'Córdoba,AR').",
            )
        if codigo == 429:
            return None, "Se alcanzó el límite temporal de consultas de OpenWeatherMap (429)."
        if codigo is not None and 500 <= codigo < 600:
            return None, f"OpenWeatherMap tuvo un problema en el servidor (HTTP {codigo})."
        return None, f"Error HTTP en OpenWeatherMap: {ocultar_api_key(err_http, clave)}"
    except requests.exceptions.Timeout:
        return None, f"La consulta superó el tiempo de espera ({HTTP_TIMEOUT_SEGUNDOS}s)."
    except requests.exceptions.ConnectionError:
        return None, "No se pudo conectar con OpenWeatherMap. Revisá tu conexión a internet."
    except requests.exceptions.RequestException as err_req:
        return None, f"Error de conexión: {ocultar_api_key(err_req, clave)}"
    except ValueError:
        return None, "La respuesta de OpenWeatherMap no vino en formato JSON válido."

    try:
        main_data = datos_json["main"]
        clima = datos_json["weather"][0]
        viento_ms = float((datos_json.get("wind") or {}).get("speed", 0.0))
        pais = str((datos_json.get("sys") or {}).get("country") or "").strip()

        return (
            {
                "ciudad": str(datos_json.get("name") or ciudad_limpia).strip(),
                "pais": pais,
                "fecha_hora": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "temperatura_c": round(float(main_data["temp"]), 1),
                "sensacion_termica_c": round(float(main_data.get("feels_like", main_data["temp"])), 1),
                "condicion_clima": str(clima.get("description", "sin descripción")).strip().lower(),
                "humedad_porcentaje": round(float(main_data["humidity"]), 1),
                "viento_kmh": round(viento_ms * 3.6, 1),
            },
            None,
        )
    except (KeyError, IndexError, TypeError, ValueError):
        return None, "La respuesta de OpenWeatherMap vino incompleta."
