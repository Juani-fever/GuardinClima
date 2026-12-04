"""Consejos de vestimenta usando Google Gemini (SDK google-genai)."""

from src.config import GEMINI_MODELOS_RESPALDO, obtener_gemini_api_key, obtener_gemini_modelo
from src.security import ocultar_api_key

try:
    from google import genai
except ImportError:
    genai = None


def construir_prompt_vestimenta(datos_clima):
    """Arma el prompt enviando todos los parámetros climáticos disponibles."""
    ciudad = datos_clima.get("ciudad") or datos_clima.get("Ciudad") or "tu ciudad"
    temp = datos_clima.get("temperatura_c")
    if temp is None:
        temp = datos_clima.get("Temperatura_C", "N/D")
    sensacion = datos_clima.get("sensacion_termica_c")
    condicion = datos_clima.get("condicion_clima") or datos_clima.get("Condicion_Clima") or "sin datos"
    humedad = datos_clima.get("humedad_porcentaje")
    if humedad is None:
        humedad = datos_clima.get("Humedad_Porcentaje", "N/D")
    viento = datos_clima.get("viento_kmh")
    if viento is None:
        viento = datos_clima.get("Viento_kmh", "N/D")

    linea_st = f"- Sensación térmica: {sensacion} °C\n" if sensacion is not None else ""
    return (
        "Sos un asistente práctico de vestimenta en español.\n"
        "Dame un consejo corto y útil para vestirme hoy según este clima:\n"
        f"- Ciudad: {ciudad}\n"
        f"- Temperatura: {temp} °C\n"
        f"{linea_st}"
        f"- Condición: {condicion}\n"
        f"- Humedad: {humedad} %\n"
        f"- Viento: {viento} km/h\n\n"
        "Respondé en 3 o 4 líneas claras (ropa, calzado/accesorios y un tip rápido)."
    )


def _mensaje_error_ia(exc, api_key):
    detalle = ocultar_api_key(exc, api_key)
    lower = detalle.lower()

    if "429" in lower or "resource_exhausted" in lower or "quota" in lower:
        return (
            "No se pudo generar el consejo con IA en este momento: se superó la cuota gratuita "
            "(error 429). La cuota depende de la cuenta/proyecto, esperá unos minutos o probá con otro."
        )
    if "401" in lower or "403" in lower or "api_key_invalid" in lower or "permission_denied" in lower:
        return (
            "No se pudo generar el consejo con IA en este momento: la GEMINI_API_KEY es inválida "
            "o no tiene permisos (401/403)."
        )
    if "404" in lower or "not_found" in lower or "not found" in lower:
        return (
            "No se pudo generar el consejo con IA en este momento: el modelo configurado no está "
            "disponible (404). Revisá GEMINI_MODEL en .env."
        )
    if "timeout" in lower or "connection" in lower or "getaddrinfo" in lower:
        return (
            "No se pudo generar el consejo con IA en este momento por un problema de conexión."
        )
    return f"No se pudo generar el consejo con IA en este momento. ({detalle})"


def obtener_consejo_vestimenta(datos_clima, api_key=None, modelo=None):
    """Pide el consejo de vestimenta a Gemini. Nunca lanza excepciones hacia el menú."""
    if genai is None:
        return (
            None,
            "No se pudo generar el consejo con IA en este momento: falta instalar google-genai.",
        )

    clave = api_key if api_key is not None else obtener_gemini_api_key()
    if not clave:
        return (
            None,
            "No se pudo generar el consejo con IA en este momento: falta GEMINI_API_KEY en .env.",
        )

    preferido = (modelo or obtener_gemini_modelo()).strip()
    modelos = [preferido] + [m for m in GEMINI_MODELOS_RESPALDO if m != preferido]
    prompt = construir_prompt_vestimenta(datos_clima)

    try:
        cliente = genai.Client(api_key=clave)
    except Exception as exc:
        return None, _mensaje_error_ia(exc, clave)

    ultimo_error = None
    for idx, nombre_modelo in enumerate(modelos):
        try:
            respuesta = cliente.models.generate_content(model=nombre_modelo, contents=prompt)
            texto = (getattr(respuesta, "text", None) or "").strip()
            if texto:
                return texto, None
            return None, "No se pudo generar el consejo con IA en este momento (respuesta vacía)."
        except Exception as exc:
            ultimo_error = exc
            msg = str(exc).lower()
            es_404 = "404" in msg or "not_found" in msg or "not found" in msg
            if idx < len(modelos) - 1 and es_404:
                continue
            return None, _mensaje_error_ia(exc, clave)

    return None, _mensaje_error_ia(ultimo_error, clave)
