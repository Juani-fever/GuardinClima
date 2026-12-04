"""Lectura y escritura de usuarios e historial climático en archivos CSV."""

import csv

from src.config import HISTORIAL_CSV, USUARIOS_CSV
from src.security import sanitizar_celda_csv, verificar_credencial

COLUMNAS_USUARIOS = ["username", "password_simulada"]
COLUMNAS_HISTORIAL = [
    "NombreDeUsuario",
    "Ciudad",
    "Fecha_Hora",
    "Temperatura_C",
    "Condicion_Clima",
    "Humedad_Porcentaje",
    "Viento_kmh",
]


def asegurar_archivo_csv(ruta, columnas):
    """Crea el archivo CSV con su cabecera si todavía no existe o está vacío."""
    try:
        ruta.parent.mkdir(parents=True, exist_ok=True)
        if not ruta.exists() or ruta.stat().st_size == 0:
            with ruta.open(mode="w", encoding="utf-8", newline="") as archivo:
                csv.writer(archivo).writerow(columnas)
        return True, ""
    except PermissionError:
        return (
            False,
            f"No se pudo abrir '{ruta.name}'. Si lo tenés abierto en Excel, cerralo y probá de nuevo.",
        )
    except OSError as exc:
        return False, f"No se pudo preparar '{ruta.name}': {exc}"


def leer_usuarios(ruta=USUARIOS_CSV):
    """Devuelve la lista de usuarios guardados en usuarios_simulados.csv."""
    ok, _ = asegurar_archivo_csv(ruta, COLUMNAS_USUARIOS)
    if not ok:
        return []

    usuarios = []
    try:
        with ruta.open(mode="r", encoding="utf-8-sig", newline="") as archivo:
            for fila in csv.DictReader(archivo):
                username = (fila.get("username") or "").strip()
                password = fila.get("password_simulada")
                if username and password is not None:
                    usuarios.append({"username": username, "password_simulada": password})
    except (OSError, csv.Error):
        return []
    return usuarios


def usuario_existe(username, ruta=USUARIOS_CSV):
    """Devuelve True si el nombre de usuario ya está registrado (sin distinguir mayúsculas)."""
    objetivo = username.strip().lower()
    if not objetivo:
        return False
    return any(u["username"].lower() == objetivo for u in leer_usuarios(ruta))


def registrar_usuario(username, password_simulada, ruta=USUARIOS_CSV):
    """Guarda un usuario nuevo en usuarios_simulados.csv."""
    ok, err = asegurar_archivo_csv(ruta, COLUMNAS_USUARIOS)
    if not ok:
        return False, err

    username_limpio = sanitizar_celda_csv(username.strip())
    if usuario_existe(username_limpio, ruta):
        return False, f"El usuario '{username_limpio}' ya existe. Elegí otro."

    try:
        with ruta.open(mode="a", encoding="utf-8", newline="") as archivo:
            escritor = csv.DictWriter(archivo, fieldnames=COLUMNAS_USUARIOS)
            escritor.writerow(
                {"username": username_limpio, "password_simulada": password_simulada}
            )
        return True, f"Usuario '{username_limpio}' registrado correctamente."
    except PermissionError:
        return False, f"No se pudo guardar en '{ruta.name}': cerrá Excel si lo tenés abierto."
    except OSError as exc:
        return False, f"Error al guardar el usuario: {exc}"


def autenticar_usuario(username, password, ruta=USUARIOS_CSV):
    """Verifica credenciales contra usuarios_simulados.csv."""
    objetivo = username.strip().lower()
    if not objetivo or not password:
        return False, None

    for usuario in leer_usuarios(ruta):
        if usuario["username"].lower() == objetivo:
            if verificar_credencial(password, usuario["password_simulada"]):
                return True, usuario["username"]
            return False, None
    return False, None


def guardar_consulta_clima(consulta, ruta=HISTORIAL_CSV):
    """Agrega una consulta climática al final de historial_global.csv."""
    ok, err = asegurar_archivo_csv(ruta, COLUMNAS_HISTORIAL)
    if not ok:
        return False, err

    try:
        fila = {
            "NombreDeUsuario": sanitizar_celda_csv(consulta["NombreDeUsuario"]),
            "Ciudad": sanitizar_celda_csv(consulta["Ciudad"]),
            "Fecha_Hora": str(consulta["Fecha_Hora"]).strip(),
            "Temperatura_C": round(float(consulta["Temperatura_C"]), 1),
            "Condicion_Clima": sanitizar_celda_csv(consulta["Condicion_Clima"]),
            "Humedad_Porcentaje": round(float(consulta["Humedad_Porcentaje"]), 1),
            "Viento_kmh": round(float(consulta["Viento_kmh"]), 1),
        }
    except (KeyError, TypeError, ValueError) as exc:
        return False, f"Datos climáticos inválidos: {exc}"

    try:
        with ruta.open(mode="a", encoding="utf-8", newline="") as archivo:
            csv.DictWriter(archivo, fieldnames=COLUMNAS_HISTORIAL).writerow(fila)
        return True, "Consulta guardada en historial_global.csv."
    except PermissionError:
        return False, f"No se pudo guardar en '{ruta.name}': cerrá Excel si lo tenés abierto."
    except OSError as exc:
        return False, f"Error al guardar la consulta: {exc}"


def _limpiar_escape_csv(texto):
    if len(texto) >= 2 and texto[0] == "'" and texto[1] in ("=", "+", "-", "@", "\t"):
        return texto[1:]
    return texto


def leer_historial(ruta=HISTORIAL_CSV):
    """Lee historial_global.csv convirtiendo los campos numéricos y saltando filas rotas."""
    ok, _ = asegurar_archivo_csv(ruta, COLUMNAS_HISTORIAL)
    if not ok:
        return []

    registros = []
    try:
        with ruta.open(mode="r", encoding="utf-8-sig", newline="") as archivo:
            for fila in csv.DictReader(archivo):
                try:
                    usuario = _limpiar_escape_csv((fila.get("NombreDeUsuario") or "").strip())
                    ciudad = _limpiar_escape_csv((fila.get("Ciudad") or "").strip())
                    fecha_hora = (fila.get("Fecha_Hora") or "").strip()
                    condicion = _limpiar_escape_csv((fila.get("Condicion_Clima") or "").strip())
                    temp = float(str(fila.get("Temperatura_C", "")).strip())
                    humedad = float(str(fila.get("Humedad_Porcentaje", "")).strip())
                    viento = float(str(fila.get("Viento_kmh", "")).strip())

                    if not (usuario and ciudad and fecha_hora and condicion):
                        continue

                    registros.append(
                        {
                            "NombreDeUsuario": usuario,
                            "Ciudad": ciudad,
                            "Fecha_Hora": fecha_hora,
                            "Temperatura_C": temp,
                            "Condicion_Clima": condicion,
                            "Humedad_Porcentaje": humedad,
                            "Viento_kmh": viento,
                        }
                    )
                except (TypeError, ValueError):
                    continue
    except (OSError, csv.Error):
        return []

    return registros
