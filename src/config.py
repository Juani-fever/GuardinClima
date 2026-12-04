"""Configuración general del proyecto y lectura de variables de entorno."""

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(dotenv_path=BASE_DIR / ".env", override=False)

USUARIOS_CSV = BASE_DIR / "usuarios_simulados.csv"
HISTORIAL_CSV = BASE_DIR / "historial_global.csv"
ENTREGABLES_DIR = BASE_DIR / "entregables"
EXCEL_GRAFICOS_PATH = ENTREGABLES_DIR / "GuardianClima_Graficos.xlsx"
PDF_DOCUMENTO_PATH = ENTREGABLES_DIR / "Documento_Proyecto_GuardianClima_ITBA.pdf"

APP_NOMBRE = "GuardianClima ITBA"
NOMBRE_GRUPO = "Equipo GuardianClima"
INTEGRANTES = [
    "Cossutta Meyer Ezequiel",
    "Faubel Gruber Dylan",
    "Feversani Juan Ignacio",
    "Ramos Joaquin",
]

OPENWEATHER_BASE_URL = "https://api.openweathermap.org/data/2.5/weather"
HTTP_TIMEOUT_SEGUNDOS = 10

GEMINI_MODELO_DEFECTO = "gemini-3.5-flash-lite"
GEMINI_MODELOS_RESPALDO = [
    "gemini-3.5-flash-lite",
    "gemini-3.5-flash",
    "gemini-3.6-flash",
    "gemini-2.5-flash",
]

MAX_INTENTOS_LOGIN = 3

_TEXTOS_EJEMPLO = ("tu_api_key", "tu_clave", "your_api_key", "placeholder", "example")


def _limpiar_clave(valor):
    if not valor:
        return None
    limpia = valor.strip().strip('"').strip("'")
    if not limpia:
        return None
    if any(t in limpia.lower() for t in _TEXTOS_EJEMPLO):
        return None
    return limpia


def obtener_openweather_api_key():
    return _limpiar_clave(os.environ.get("OPENWEATHER_API_KEY"))


def obtener_gemini_api_key():
    return _limpiar_clave(os.environ.get("GEMINI_API_KEY"))


def obtener_gemini_modelo():
    modelo = os.environ.get("GEMINI_MODEL", "").strip()
    return modelo if modelo else GEMINI_MODELO_DEFECTO


def estado_configuracion_apis():
    return {
        "openweathermap": obtener_openweather_api_key() is not None,
        "gemini": obtener_gemini_api_key() is not None,
    }
