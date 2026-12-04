"""Validaciones de seguridad, generación de contraseñas y protección de datos."""

import hashlib
import hmac
import re
import secrets
import string

CARACTERES_ESPECIALES = "!@#$%^&*()-_=+[]{}|;:,.<>?/"
_ESPECIALES_SUGERENCIA = "!@#$%^&*-_=+?."
_REGEX_USERNAME = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9._-]{2,29}$")
_PREFIJOS_FORMULA = ("=", "+", "-", "@", "\t")

CONTRASENAS_COMUNES = {
    "123456",
    "12345678",
    "123456789",
    "password",
    "password123",
    "contraseña",
    "contrasena",
    "qwerty",
    "qwerty123",
    "abc123",
    "admin123",
    "guardian123",
    "clave123",
}


def validar_nombre_usuario(username):
    """Verifica que el usuario tenga entre 3 y 30 caracteres válidos para CSV."""
    if not isinstance(username, str) or not username.strip():
        return False, "El nombre de usuario no puede estar vacío."

    limpio = username.strip()
    if len(limpio) < 3 or len(limpio) > 30:
        return False, "El nombre de usuario debe tener entre 3 y 30 caracteres."

    if not _REGEX_USERNAME.match(limpio):
        return (
            False,
            "Usá solo letras, números, punto (.), guion (-) o guion bajo (_), "
            "sin espacios ni comas, y empezando con letra, número o '_'.",
        )
    return True, ""


def validar_contrasena(password, username=""):
    """Valida una contraseña según 5 criterios principales y reglas básicas de higiene."""
    if not isinstance(password, str):
        password = ""

    reglas_incumplidas = []
    recomendaciones = []

    if len(password) < 8:
        reglas_incumplidas.append("mínimo 8 caracteres")
        recomendaciones.append("usar al menos 8 caracteres (idealmente 12 o más)")
    elif len(password) < 12:
        recomendaciones.append("alargarla a 12 o más caracteres")

    if not any(c.isupper() for c in password):
        reglas_incumplidas.append("al menos una letra mayúscula")
        recomendaciones.append("sumar una mayúscula (A-Z)")

    if not any(c.islower() for c in password):
        reglas_incumplidas.append("al menos una letra minúscula")
        recomendaciones.append("sumar una minúscula (a-z)")

    if not any(c.isdigit() for c in password):
        reglas_incumplidas.append("al menos un número")
        recomendaciones.append("agregar algún número (0-9)")

    if not any(c in CARACTERES_ESPECIALES for c in password):
        reglas_incumplidas.append("al menos un símbolo especial (!@#$%...)")
        recomendaciones.append("incluir un símbolo como !, @, # o $")

    if any(c in {" ", "\t", "\r", "\n", ","} for c in password):
        reglas_incumplidas.append("no incluir espacios ni comas")
        recomendaciones.append("sacar espacios o comas")

    clave_min = password.lower()
    if clave_min in CONTRASENAS_COMUNES:
        reglas_incumplidas.append("no usar una contraseña muy común")
        recomendaciones.append("elegir una combinación propia y menos predecible")

    usuario_limpio = username.strip().lower()
    if len(usuario_limpio) >= 3 and usuario_limpio in clave_min:
        reglas_incumplidas.append("no incluir tu nombre de usuario")
        recomendaciones.append("quitar el nombre de usuario de la clave")

    valida = len(reglas_incumplidas) == 0
    if valida:
        nivel = "Muy Fuerte" if len(password) >= 12 else "Fuerte"
        mensaje = f"Contraseña aceptada ({nivel})."
    else:
        nivel = "Débil"
        reglas_txt = ", ".join(reglas_incumplidas)
        recs_txt = ", ".join(dict.fromkeys(recomendaciones))
        mensaje = (
            f"Tu contraseña no cumple con: {reglas_txt}. "
            f"Para hacerla más segura, considerá: {recs_txt}."
        )

    return {
        "valida": valida,
        "nivel": nivel,
        "reglas_incumplidas": reglas_incumplidas,
        "recomendaciones": recomendaciones,
        "mensaje": mensaje,
    }


def generar_sugerencia_contrasena(longitud=12, username=""):
    """Genera una contraseña aleatoria segura usando secrets."""
    largo = max(int(longitud), 12)
    alfabeto = string.ascii_uppercase + string.ascii_lowercase + string.digits + _ESPECIALES_SUGERENCIA

    for _ in range(20):
        chars = [
            secrets.choice(string.ascii_uppercase),
            secrets.choice(string.ascii_lowercase),
            secrets.choice(string.digits),
            secrets.choice(_ESPECIALES_SUGERENCIA),
        ]
        for _ in range(largo - 4):
            chars.append(secrets.choice(alfabeto))
        secrets.SystemRandom().shuffle(chars)
        candidata = "".join(chars)
        if validar_contrasena(candidata, username=username)["valida"]:
            return candidata

    return "".join(chars)


def verificar_credencial(ingresada, almacenada):
    """Compara dos claves de forma segura con hmac.compare_digest."""
    if not isinstance(ingresada, str) or not isinstance(almacenada, str):
        return False
    return hmac.compare_digest(ingresada.encode("utf-8"), almacenada.encode("utf-8"))


def sanitizar_celda_csv(valor):
    """Evita saltos de línea y prefijos que Excel interpreta como fórmulas."""
    texto = str(valor).replace("\r", " ").replace("\n", " ").strip()
    if texto.startswith(_PREFIJOS_FORMULA):
        return f"'{texto}"
    return texto


def ocultar_api_key(texto, api_key):
    """Reemplaza la API key por [OCULTA] si aparece dentro de un mensaje de error."""
    resultado = str(texto)
    if api_key and len(api_key.strip()) >= 4:
        resultado = resultado.replace(api_key.strip(), "[OCULTA]")
    return resultado


def ejemplo_hash_con_sal(texto_demo):
    """Ejemplo real de hashing con sal (PBKDF2-HMAC-SHA256) para mostrar en Acerca de."""
    iteraciones = 100_000
    salt_hex = secrets.token_hex(16)
    hash_bytes = hashlib.pbkdf2_hmac(
        "sha256",
        texto_demo.encode("utf-8"),
        bytes.fromhex(salt_hex),
        iteraciones,
    )
    return {
        "algoritmo": "PBKDF2-HMAC-SHA256",
        "iteraciones": iteraciones,
        "salt": salt_hex,
        "hash": hash_bytes.hex(),
    }
